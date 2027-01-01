/* Lago Totora -- two villages woven out of reeds on a lake four thousand
   metres up: its painted reeds, cloth and stone, its sounds, and everything on
   it that moves (app/game/maps/relay/totora.py places it all).

   The rig kinds
     who carries a flag is WATCHED here, by nearly everybody:
     totora_sundisc     the disc of gold on the temple: turns to whoever runs
                        with a flag and lights them up
     totora_condorhead  the great condors' heads, which follow carriers, and cry
                        when their own flag goes
     totora_pumahead    the two puma boats' heads, which roar for a capture
     totora_llama, totora_llamahead
                        llamas you can hide behind: chew, hum, stare, spit
     totora_frogpool    the crystal pool: the frog as big as a car, who swims
                        over to look at you through the glass
     totora_condors     three live ones on the wind; one comes down to look
     totora_egg         two eggs in the nest by the flag, and who is in them
     on the water
     totora_race        puma boats racing round the islands all afternoon
     totora_ferry       the ferry, with the bus on it, and the dog on the bus
     totora_match       football on the floating pitch; every attack ends in the
                        lake, and the goalkeeper has brought a rod (easter egg)
     totora_moored, totora_ducks, totora_flock, totora_padfrogs
                        boats at their moorings, ducks, flamingos, small frogs
     totora_ripples     rings round everybody's feet in the shallows, and the
                        reeds giving under them on the villages
     totora_glints, totora_sway, totora_cascade, totora_spout, totora_moonglow
                        sun on the water, wind in the reeds, water down the stone
     in the villages and the market
     totora_vendor      everybody at work: selling, weaving, binding, hammering,
                        stirring, spinning, playing the pipes, sitting about
     totora_diner, totora_fisher, totora_fans, totora_band, totora_dancers
     totora_windmill, totora_heron, totora_sail, totora_sails, totora_crane,
     totora_bunting, totora_laundry, totora_streamer, totora_flagpole,
     totora_smoke, totora_fire, totora_radio, totora_fishpen
     totora_cuyes       the guinea pigs of the palace (easter egg)
     totora_selfie      the llama in sunglasses: stand by her and the camera
                        goes off, and there is a frog in the picture (easter egg)
     totora_ovni        the woven saucer, when it thinks nobody is looking
                        (easter egg)
     and
     totora_shaft, totora_sunboat   the light in the temple's way, and its gold
     totora_peaks, totora_storm     the snows all round, the thunderhead over
                        them (it comes nearer in overtime) and its rainbow
     totora_fireworks   a capture */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;

  // ================================================================ decals
  var T = global.Textures;
  function seeded(seed) {
    var s = seed % 2147483647;
    if (s <= 0) s += 2147483646;
    return function () { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  }
  if (T && T.registerPainter) {
    var S = T.CELL || 128;
    var paint = function (name, fn) { T.registerPainter('totora_' + name, fn); };
    // words in a decal, squeezed to the width there is
    var words = function (c, text, x, y, size, colour, wide, font) {
      c.save();
      c.fillStyle = colour; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.font = 'bold ' + size + 'px ' + (font || 'Verdana, sans-serif');
      var w = c.measureText(text).width, k = wide && w > wide ? wide / w : 1;
      c.translate(x, y); c.scale(k, 1); c.fillText(text, 0, 0);
      c.restore();
    };

    // laid totora: long stalks side by side, a joint here and there, bound
    var stalks = function (seed, along) {
      return function (c) {
        var r = seeded(seed);
        var rect = function (u, v, w, h) { if (along) c.fillRect(u, v, w, h); else c.fillRect(v, u, h, w); };
        c.clearRect(0, 0, S, S);
        for (var v = 0; v < S; v += 4) {
          var k = r();
          c.fillStyle = k < 0.45 ? 'rgba(112,70,10,' + (0.10 + r() * 0.2).toFixed(2) + ')' :
            'rgba(255,240,180,' + (0.06 + r() * 0.2).toFixed(2) + ')';
          rect(0, v, S, 3);
          c.fillStyle = 'rgba(80,46,6,0.34)';
          rect(0, v + 3, S, 1);
          for (var j = 0; j < 3; j++) {
            c.fillStyle = 'rgba(96,58,12,0.3)';
            rect(r() * S, v, 2, 3);
          }
        }
      };
    };
    paint('reed', stalks(11, true));
    paint('reedz', stalks(12, false));
    // matting for walls: reeds plaited over and under, a dark line at each turn
    paint('mat', function (c) {
      c.clearRect(0, 0, S, S);
      var n = 8, w = S / n;
      for (var i = 0; i < n; i++) {
        for (var j = 0; j < n; j++) {
          var over = (i + j) % 2 === 0, x = i * w, y = j * w;
          for (var k = 0; k < 4; k++) {
            c.fillStyle = k % 2 ? 'rgba(255,238,170,0.20)' : 'rgba(120,76,14,0.22)';
            if (over) c.fillRect(x, y + k * w / 4, w, w / 4 - 0.8);
            else c.fillRect(x + k * w / 4, y, w / 4 - 0.8, w);
          }
          c.fillStyle = 'rgba(84,48,8,0.42)';
          if (over) { c.fillRect(x, y, 1.6, w); c.fillRect(x + w - 1.6, y, 1.6, w); }
          else { c.fillRect(x, y, w, 1.6); c.fillRect(x, y + w - 1.6, w, 1.6); }
        }
      }
    });
    // thatch: strands hanging down, the ends of each course ragged
    paint('thatch', function (c) {
      var r = seeded(23);
      c.clearRect(0, 0, S, S);
      for (var x = 0; x < S; x += 3) {
        var d = r();
        c.fillStyle = d < 0.5 ? 'rgba(104,64,10,' + (0.12 + r() * 0.24).toFixed(2) + ')' :
          'rgba(255,236,168,' + (0.08 + r() * 0.22).toFixed(2) + ')';
        c.fillRect(x, 0, 2.4, S);
      }
      for (var row = 1; row <= 4; row++) {
        for (x = 0; x < S; x += 3) {
          c.fillStyle = 'rgba(74,42,6,0.5)';
          c.fillRect(x, row * S / 4 - 3 - r() * 7, 2, 3 + r() * 5);
        }
      }
    });
    // a feather of reeds: a shaft and the barbs either side of it
    paint('feather', function (c) {
      c.clearRect(0, 0, S, S);
      for (var y = -S; y < S * 2; y += 6) {
        c.strokeStyle = 'rgba(70,40,6,0.26)'; c.lineWidth = 2;
        c.beginPath(); c.moveTo(64, y); c.lineTo(0, y + 44); c.stroke();
        c.beginPath(); c.moveTo(64, y); c.lineTo(S, y + 44); c.stroke();
        c.strokeStyle = 'rgba(255,244,200,0.22)'; c.lineWidth = 1.4;
        c.beginPath(); c.moveTo(64, y + 3); c.lineTo(0, y + 47); c.stroke();
        c.beginPath(); c.moveTo(64, y + 3); c.lineTo(S, y + 47); c.stroke();
      }
      c.fillStyle = 'rgba(255,248,220,0.55)'; c.fillRect(61, 0, 6, S);
      c.fillStyle = 'rgba(60,34,6,0.4)'; c.fillRect(0, 0, 3, S); c.fillRect(S - 3, 0, 3, S);
    });
    // a fish's scales, row over row
    paint('scale', function (c) {
      c.clearRect(0, 0, S, S);
      for (var y = 0; y <= 8; y++) {
        for (var x = -1; x <= 8; x++) {
          var cx = x * 16 + (y % 2) * 8 + 8, cy = y * 16;
          c.fillStyle = (x * 3 + y) % 4 === 0 ? 'rgba(255,255,255,0.26)' : 'rgba(255,255,255,0.10)';
          c.beginPath(); c.arc(cx, cy, 9, 0, Math.PI); c.fill();
          c.strokeStyle = 'rgba(6,40,60,0.38)'; c.lineWidth = 2;
          c.beginPath(); c.arc(cx, cy, 9, 0, Math.PI); c.stroke();
        }
      }
    });
    // wool: tight curls
    paint('wool', function (c) {
      var r = seeded(71);
      c.clearRect(0, 0, S, S);
      for (var i = 0; i < 170; i++) {
        var x = r() * S, y = r() * S, w = 4 + r() * 4, a = r() * TAU;
        c.strokeStyle = r() < 0.55 ? 'rgba(90,66,40,0.20)' : 'rgba(255,255,255,0.34)';
        c.lineWidth = 2;
        c.beginPath(); c.arc(x, y, w, a, a + 4.2); c.stroke();
      }
    });
    // a market awning: broad stripes, a scalloped hem
    paint('awning', function (c) {
      c.clearRect(0, 0, S, S);
      c.fillStyle = 'rgba(255,252,240,0.94)';
      for (var i = 0; i < 4; i++) c.fillRect(i * 32 + 16, 0, 16, S);
      c.fillStyle = 'rgba(0,0,0,0.14)';
      for (i = 0; i < 8; i++) c.fillRect(i * 16, 0, 1.5, S);
      c.fillStyle = 'rgba(60,20,20,0.16)'; c.fillRect(0, 112, S, 16);
    });
    // aguayo: the cloth everything is carried in -- bands of colour, stepped
    // diamonds, hooks and zigzags between them
    var CLOTHS = [['#ff2f8f', '#ffd21f', '#12c2bd', '#8332d8', '#ff7d1c', '#f8f4e8'],
                  ['#d8203a', '#ff7d1c', '#ffd21f', '#2a8ae0', '#9ade2c', '#1c1c2c'],
                  ['#12c2bd', '#ff2f8f', '#f8f4e8', '#ff7d1c', '#8332d8', '#ffd21f']];
    CLOTHS.forEach(function (p, n) {
      paint('aguayo' + (n + 1), function (c) {
        c.fillStyle = p[0]; c.fillRect(0, 0, S, S);
        var y = 0, i, k, bands = [6, 4, 26, 4, 6, 4, 24, 4, 6, 4, 26, 4, 6, 4];
        bands.forEach(function (h, b) {
          if (h < 10) { c.fillStyle = p[(b * 2 + 1) % 6]; c.fillRect(0, y, S, h); y += h; return; }
          c.fillStyle = b === 6 ? p[5] : p[(b + 3) % 6]; c.fillRect(0, y, S, h);
          for (i = 0; i < 4; i++) {
            var cx = i * 32 + 16, cy = y + h / 2;
            if (b === 6) {
              // zigzag
              c.strokeStyle = p[0]; c.lineWidth = 5; c.beginPath();
              c.moveTo(cx - 16, cy + 8); c.lineTo(cx, cy - 8); c.lineTo(cx + 16, cy + 8); c.stroke();
              c.fillStyle = p[3]; c.fillRect(cx - 3, cy + 3, 6, 6);
            } else {
              // a stepped diamond, and one inside it
              for (k = 0; k < 4; k++) {
                c.fillStyle = p[b === 2 ? 5 : 1];
                c.fillRect(cx - 14 + k * 4, cy - 2 - k * 3.4, 28 - k * 8, 4 + k * 6.8);
              }
              c.fillStyle = p[b === 2 ? 0 : 4];
              c.fillRect(cx - 4, cy - 4, 8, 8);
              c.fillStyle = p[2]; c.fillRect(cx + 14, cy - 3, 4, 6);
            }
          }
          y += h;
        });
        for (y = 0; y < S; y += 2) { c.fillStyle = 'rgba(0,0,0,0.07)'; c.fillRect(0, y, S, 1); }
      });
    });
    // ...and one to lay over any colour (a team's): the same bands in light and shade
    paint('weave', function (c) {
      c.clearRect(0, 0, S, S);
      [[4, 5], [14, 3], [52, 4], [72, 4], [111, 3], [119, 5]].forEach(function (b, i) { c.fillStyle = i % 2 ? 'rgba(20,10,20,0.4)' : 'rgba(255,246,226,0.85)'; c.fillRect(0, b[0], S, b[1]); });
      for (var i = 0; i < 4; i++) {
        var x = i * 32 + 16, k;
        for (k = 0; k < 4; k++) {
          c.fillStyle = 'rgba(255,246,226,0.8)'; c.fillRect(x - 13 + k * 3.6, 32 - k * 3.4, 26 - k * 7.2, 4 + k * 6.8); c.fillRect(x - 13 + k * 3.6, 92 - k * 3.4, 26 - k * 7.2, 4 + k * 6.8);
        }
        c.fillStyle = 'rgba(20,10,20,0.45)'; c.fillRect(x - 4, 30, 8, 8); c.fillRect(x - 4, 90, 8, 8);
        c.strokeStyle = 'rgba(255,210,30,0.9)'; c.lineWidth = 3.4; c.beginPath(); c.moveTo(x - 16, 69); c.lineTo(x, 57); c.lineTo(x + 16, 69); c.stroke();
      }
      for (var y = 0; y < S; y += 2) { c.fillStyle = 'rgba(0,0,0,0.07)'; c.fillRect(0, y, S, 1); }
    });
    // a window: a pane in four, somebody's curtains, the sky in it
    paint('window', function (c) {
      c.fillStyle = '#8f5c34'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#7fd4f4'; c.fillRect(12, 12, 104, 104);
      c.fillStyle = 'rgba(255,255,255,0.65)';
      c.beginPath(); c.moveTo(20, 100); c.lineTo(72, 14); c.lineTo(94, 14); c.lineTo(42, 100); c.fill();
      c.fillStyle = '#ff7d1c'; c.fillRect(12, 12, 24, 104); c.fillRect(92, 12, 24, 104);
      c.fillStyle = '#ffd21f'; for (var y = 18; y < 112; y += 16) { c.fillRect(12, y, 24, 5); c.fillRect(92, y, 24, 5); }
      c.fillStyle = '#8f5c34'; c.fillRect(60, 8, 8, 112); c.fillRect(8, 60, 112, 8);
    });
    // a solar panel: dark cells, bright wires, the sun going across it
    paint('solar', function (c) {
      c.fillStyle = '#dfe8f0'; c.fillRect(0, 0, S, S);
      for (var y = 0; y < 4; y++) {
        for (var x = 0; x < 6; x++) {
          c.fillStyle = (x + y) % 2 ? '#16357e' : '#1b4094'; c.fillRect(4 + x * 20.4, 4 + y * 30.4, 18.6, 28.6);
          c.fillStyle = 'rgba(200,225,255,0.5)'; c.fillRect(4 + x * 20.4 + 6, 4 + y * 30.4, 1, 28.6); c.fillRect(4 + x * 20.4 + 12, 4 + y * 30.4, 1, 28.6);
        }
      }
      c.fillStyle = 'rgba(255,255,255,0.22)';
      c.beginPath(); c.moveTo(10, S); c.lineTo(70, 0); c.lineTo(100, 0); c.lineTo(40, S); c.fill();
    });
    // a thicket of growing totora from the side
    paint('bed', function (c) {
      var r = seeded(37);
      c.clearRect(0, 0, S, S);
      c.fillStyle = 'rgba(16,44,14,0.42)'; c.fillRect(0, 0, S, S);
      for (var i = 0; i < 74; i++) {
        var x = r() * S, w = 1.6 + r() * 2.6, top = r() * r() * 46;
        var col = ['120,172,58', '148,196,74', '92,146,48', '172,206,92', '204,190,96'][Math.floor(r() * 5)];
        c.fillStyle = 'rgba(' + col + ',0.92)';
        c.save(); c.translate(x, S); c.rotate((r() - 0.5) * 0.12); c.fillRect(0, -S + top, w, S - top + 4); c.restore();
        if (r() < 0.24) { c.fillStyle = '#7e451c'; c.fillRect(x - 1.5, top - 2, 5, 13); }
      }
      var g = c.createLinearGradient(0, 64, 0, S);
      g.addColorStop(0, 'rgba(8,30,20,0)'); g.addColorStop(1, 'rgba(8,30,20,0.55)');
      c.fillStyle = g; c.fillRect(0, 0, S, S);
    });
    // fitted stones: courses that wander, joints you could not get a knife in
    var stones = function (seed, cols, rows) {
      return function (c) {
        var r = seeded(seed), i, j;
        c.clearRect(0, 0, S, S);
        var X = [], Y = [];
        for (j = 0; j <= rows; j++) {
          X.push([]); Y.push([]);
          for (i = 0; i <= cols; i++) {
            var edgeX = i === 0 || i === cols, edgeY = j === 0 || j === rows;
            X[j].push((i + (edgeX ? 0 : (r() - 0.5) * 0.5 + (j % 2 ? 0.24 : -0.24))) * S / cols);
            Y[j].push((j + (edgeY ? 0 : (r() - 0.5) * 0.36)) * S / rows);
          }
        }
        for (j = 0; j < rows; j++) {
          for (i = 0; i < cols; i++) {
            var p = [[X[j][i], Y[j][i]], [X[j][i + 1], Y[j][i + 1]], [X[j + 1][i + 1], Y[j + 1][i + 1]],
                     [X[j + 1][i], Y[j + 1][i]]];
            var d = r();
            c.beginPath();
            p.forEach(function (q, k) { if (k) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); });
            c.closePath();
            c.fillStyle = d < 0.5 ? 'rgba(20,28,40,' + (d * 0.36).toFixed(2) + ')' :
              'rgba(255,255,255,' + ((d - 0.5) * 0.46).toFixed(2) + ')';
            c.fill();
            c.save(); c.clip();
            // the pillow of each stone: lit along the top, dark underneath
            c.lineWidth = 7; c.strokeStyle = 'rgba(255,255,255,0.26)';
            c.beginPath(); c.moveTo(p[0][0], p[0][1] + 2); c.lineTo(p[1][0], p[1][1] + 2); c.stroke();
            c.strokeStyle = 'rgba(0,0,0,0.24)';
            c.beginPath(); c.moveTo(p[3][0], p[3][1] - 1); c.lineTo(p[2][0], p[2][1] - 1); c.stroke();
            c.restore();
            c.lineWidth = 2.6; c.strokeStyle = 'rgba(24,34,44,0.72)'; c.stroke();
          }
        }
      };
    };
    paint('stone1', stones(5, 3, 2));
    paint('stone2', stones(17, 4, 2));
    paint('stone3', stones(43, 3, 3));
    // paving: flagstones of all sizes, moss in the joints
    paint('paving', function (c) {
      c.clearRect(0, 0, S, S);
      var r = seeded(97);
      [[0, 0, 44, 40], [44, 0, 48, 26], [92, 0, 36, 52], [44, 26, 48, 34], [0, 40, 44, 44], [92, 52, 36, 30],
       [44, 60, 48, 40], [0, 84, 26, 44], [26, 84, 18, 44], [44, 100, 48, 28], [92, 82, 36, 46]].forEach(function (q) {
        var d = r();
        c.fillStyle = d < 0.5 ? 'rgba(120,60,20,' + (d * 0.4).toFixed(2) + ')' : 'rgba(255,255,255,' + ((d - 0.5) * 0.6).toFixed(2) + ')';
        c.fillRect(q[0], q[1], q[2], q[3]);
        c.strokeStyle = 'rgba(96,58,30,0.42)'; c.lineWidth = 2.4; c.strokeRect(q[0], q[1], q[2], q[3]);
        c.fillStyle = 'rgba(255,255,255,0.22)'; c.fillRect(q[0] + 3, q[1] + 3, q[2] - 6, 2.5);
      });
    });
    // the sun, in inlay
    paint('sun', function (c) {
      c.fillStyle = '#f0b52a'; c.fillRect(0, 0, S, S);
      c.save(); c.translate(64, 64);
      for (var i = 0; i < 16; i++) {
        c.rotate(TAU / 16);
        c.fillStyle = i % 2 ? '#d8472a' : '#fff0b0';
        c.beginPath(); c.moveTo(-7, -34); c.lineTo(0, -62); c.lineTo(7, -34); c.fill();
      }
      c.restore();
      c.fillStyle = '#ffdf6a'; c.fillRect(32, 32, 64, 64);
      c.fillStyle = '#7a3a12';
      c.fillRect(44, 50, 14, 10); c.fillRect(70, 50, 14, 10); c.fillRect(60, 56, 8, 18);
      c.fillRect(46, 80, 36, 7); c.fillRect(46, 76, 6, 5); c.fillRect(76, 76, 6, 5);
    });
    // ...and the moon, asleep
    paint('moon', function (c) {
      c.fillStyle = '#2c5fa8'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#ffffff';
      [[14, 18], [30, 104], [108, 22], [116, 84], [70, 8], [10, 66], [92, 116]].forEach(function (q) { c.fillRect(q[0], q[1], 4, 4); });
      c.fillStyle = '#dfeaf6'; c.fillRect(30, 26, 68, 76); c.fillRect(24, 34, 80, 60);
      c.fillStyle = '#b9cfe6'; c.fillRect(78, 34, 26, 60); c.fillRect(74, 26, 24, 76);
      c.fillStyle = '#35548a';
      c.fillRect(38, 56, 16, 4); c.fillRect(34, 52, 5, 5); c.fillRect(53, 52, 5, 5);
      c.fillRect(70, 56, 16, 4); c.fillRect(66, 52, 5, 5); c.fillRect(85, 52, 5, 5);
      c.fillRect(60, 58, 6, 16); c.fillRect(52, 84, 22, 5);
    });
    // a carved frieze: frog, wave, frog, stepped along
    paint('frieze', function (c) {
      c.clearRect(0, 0, S, S);
      c.fillStyle = 'rgba(16,60,60,0.55)';
      for (var k = 0; k < 4; k++) {
        var x = k * 32;
        c.fillRect(x + 2, 88, 28, 10); c.fillRect(x + 2, 62, 8, 30); c.fillRect(x + 2, 62, 20, 8);
        c.fillRect(x + 15, 62, 8, 18); c.fillRect(x + 12, 74, 10, 7);
        c.fillRect(x + 6, 24, 20, 20); c.fillRect(x + 2, 18, 8, 8); c.fillRect(x + 22, 18, 8, 8);
        c.fillRect(x + 1, 40, 7, 10); c.fillRect(x + 24, 40, 7, 10);
      }
      c.fillRect(0, 4, S, 6); c.fillRect(0, 110, S, 8);
    });
    // the temple's paintings, in something that still glows: the frog who
    // holds up the lake, the condor who carries the sun, the puma who swims
    var glyph = function (draw) {
      return function (c) {
        c.fillStyle = '#0f4a52'; c.fillRect(0, 0, S, S);
        c.strokeStyle = '#ffcf4a'; c.lineWidth = 5; c.strokeRect(5, 5, 118, 118);
        c.fillStyle = '#1c7a80';
        for (var i = 0; i < 6; i++) { c.fillRect(10 + i * 18.4, 10, 10, 6); c.fillRect(14 + i * 18.4, 112, 10, 6); }
        draw(c);
      };
    };
    paint('glyph1', glyph(function (c) {
      c.fillStyle = '#5fffe0';
      c.fillRect(40, 46, 48, 44); c.fillRect(32, 34, 18, 18); c.fillRect(78, 34, 18, 18);
      c.fillRect(22, 74, 18, 26); c.fillRect(88, 74, 18, 26); c.fillRect(16, 96, 24, 8); c.fillRect(88, 96, 24, 8);
      c.fillStyle = '#ffcf4a'; c.fillRect(37, 39, 8, 8); c.fillRect(83, 39, 8, 8);
      c.fillStyle = '#0f4a52'; c.fillRect(46, 62, 36, 5); c.fillRect(56, 74, 16, 16); c.fillStyle = '#ff7d5a'; c.fillRect(60, 78, 8, 8);
      c.fillStyle = '#8ff7ff'; for (var i = 0; i < 5; i++) c.fillRect(20 + i * 19, 20 + (i % 2) * 6, 13, 5);
    }));
    paint('glyph2', glyph(function (c) {
      c.fillStyle = '#ffcf4a'; c.fillRect(50, 22, 28, 28); for (var i = 0; i < 4; i++) { c.fillRect(30 + i * 20, 17, 4, 8); }
      c.fillStyle = '#5fffe0'; c.fillRect(54, 54, 20, 44); c.fillRect(48, 94, 32, 10);
      for (i = 0; i < 4; i++) { c.fillRect(42 - i * 9, 56 + i * 7, 8, 34 - i * 5); c.fillRect(78 + i * 9, 56 + i * 7, 8, 34 - i * 5); }
      c.fillStyle = '#ff7d5a'; c.fillRect(58, 50, 12, 8);
      c.fillStyle = '#0f4a52'; c.fillRect(56, 30, 5, 5); c.fillRect(68, 30, 5, 5); c.fillRect(56, 41, 17, 3);
    }));
    paint('glyph3', glyph(function (c) {
      c.fillStyle = '#5fffe0'; c.fillRect(24, 48, 62, 26); c.fillRect(78, 34, 28, 26); c.fillRect(80, 28, 8, 8); c.fillRect(97, 28, 8, 8);
      c.fillRect(28, 72, 10, 16); c.fillRect(48, 72, 10, 16); c.fillRect(66, 72, 10, 16); c.fillRect(16, 30, 9, 26);
      c.fillStyle = '#ffcf4a'; c.fillRect(84, 40, 6, 6); c.fillRect(97, 40, 6, 6); for (var i = 0; i < 4; i++) c.fillRect(32 + i * 12, 55, 7, 7);
      c.fillStyle = '#8ff7ff'; for (i = 0; i < 6; i++) c.fillRect(14 + i * 17, 92 + (i % 2) * 6, 13, 6);
    }));
    // a fishing net (printed on nothing: a sticker)
    paint('net', function (c) {
      c.clearRect(0, 0, S, S);
      c.strokeStyle = 'rgba(244,236,206,0.95)'; c.lineWidth = 2;
      for (var i = -8; i < 16; i++) {
        c.beginPath(); c.moveTo(i * 16, 0); c.lineTo(i * 16 + S, S); c.stroke();
        c.beginPath(); c.moveTo(i * 16 + S, 0); c.lineTo(i * 16, S); c.stroke();
      }
      c.fillStyle = '#ff7d1c'; for (i = 0; i < 4; i++) c.fillRect(i * 32 + 11, 0, 10, 8);
    });
    // the school's blackboard
    paint('blackboard', function (c) {
      c.fillStyle = '#8f5c34'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#1f5a46'; c.fillRect(6, 6, 116, 116);
      words(c, 'TODAY: KNOTS', 64, 20, 13, '#fff6d8', 106);
      words(c, '2 reeds + 2 reeds', 64, 42, 12, '#bff5dc', 104);
      words(c, '= 1 boat', 64, 58, 13, '#ffd21f', 100);
      c.strokeStyle = '#ffffff'; c.lineWidth = 2;
      c.beginPath(); c.moveTo(26, 88); c.quadraticCurveTo(64, 112, 102, 88); c.lineTo(108, 74); c.moveTo(26, 88); c.lineTo(20, 74); c.stroke();
      c.beginPath(); c.moveTo(64, 98); c.lineTo(64, 72); c.lineTo(84, 88); c.lineTo(64, 90); c.stroke();
      words(c, 'who drew the frog?', 64, 115, 9, '#ff9ac8', 104);
    });
    // on the noticeboards
    paint('frogposter', function (c) {
      c.fillStyle = '#fff4d0'; c.fillRect(0, 0, S, S);
      words(c, 'HAVE YOU SEEN', 64, 15, 13, '#b3203a', 116); words(c, 'THIS FROG?', 64, 31, 17, '#b3203a', 116);
      c.fillStyle = '#4fae5a'; c.fillRect(36, 54, 56, 34); c.fillRect(32, 44, 20, 18); c.fillRect(76, 44, 20, 18); c.fillRect(24, 76, 16, 16); c.fillRect(88, 76, 16, 16);
      c.fillStyle = '#ffd21f'; c.fillRect(37, 48, 10, 8); c.fillRect(81, 48, 10, 8); c.fillStyle = '#1b1d20'; c.fillRect(41, 48, 4, 8); c.fillRect(85, 48, 4, 8);
      c.fillRect(44, 72, 40, 3);
      words(c, 'SHE HAS SEEN YOU', 64, 106, 12, '#1b1d20', 116); words(c, '(size: bus)', 64, 119, 9, '#5a4a3a', 110);
    });
    paint('raceposter', function (c) {
      var g = c.createLinearGradient(0, 0, 0, S); g.addColorStop(0, '#ff7d1c'); g.addColorStop(1, '#ff2f8f'); c.fillStyle = g; c.fillRect(0, 0, S, S);
      c.fillStyle = '#ffd21f'; c.beginPath(); c.arc(64, 60, 30, 0, TAU); c.fill();
      c.fillStyle = '#1a84dc'; c.fillRect(0, 84, S, 44);
      c.fillStyle = '#8f4a12'; c.fillRect(24, 74, 66, 12); c.fillRect(84, 50, 14, 30); c.fillRect(82, 40, 24, 18); c.fillRect(80, 34, 7, 8); c.fillRect(100, 34, 7, 8);
      c.fillStyle = '#7dff5a'; c.fillRect(88, 45, 5, 4); c.fillRect(98, 45, 5, 4);
      words(c, 'GRAN REGATA', 64, 14, 16, '#ffffff', 118); words(c, 'DE PUMAS', 64, 30, 13, '#fff2b0', 110);
      words(c, 'SUNDAY. EVERY SUNDAY.', 64, 100, 10, '#ffffff', 116); words(c, 'BRING A PADDLE', 64, 115, 11, '#ffd21f', 112);
    });
    paint('menu', function (c) {
      c.fillStyle = '#5d3a20'; c.fillRect(0, 0, S, S); c.fillStyle = '#26303a'; c.fillRect(6, 6, 116, 116);
      words(c, 'MENU', 64, 19, 16, '#ffd21f', 100);
      ['TROUT', 'TROUT, FRIED', 'TROUT, SURPRISED', 'POTATO (4,000 KINDS)', 'SOUP OF THE LAKE'].forEach(function (t, i) {
        words(c, t, 64, 38 + i * 15, 11, ['#ffffff', '#ffb3d2', '#bff5dc', '#ffe0a0', '#a8e4ff'][i], 108);
      });
      words(c, 'no frog. ever.', 64, 114, 10, '#7dff5a', 100);
    });
    // the side of the bus on the ferry
    paint('bus', function (c) {
      c.fillStyle = '#f8f4e8'; c.fillRect(0, 0, S, S);
      c.fillStyle = '#d8203a'; c.fillRect(0, 74, S, 20); c.fillStyle = '#ffd21f'; c.fillRect(0, 94, S, 8); c.fillStyle = '#12c2bd'; c.fillRect(0, 102, S, 26);
      for (var i = 0; i < 6; i++) { c.fillStyle = '#1d3248'; c.fillRect(6 + i * 20, 22, 16, 34); c.fillStyle = 'rgba(255,255,255,0.45)'; c.fillRect(6 + i * 20, 22, 5, 34); }
      words(c, 'EXPRESO LAGO', 64, 85, 13, '#ffffff', 118); words(c, 'floats, mostly', 64, 115, 11, '#ffffff', 100);
      words(c, 'SOY PUNTUAL (A VECES)', 64, 11, 9, '#b3203a', 118);
    });
  }

  // ================================================================ sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    var sound = function (name, fn) { GA.register('br_totora_' + name, fn); };
    // a run of notes: [when (ms), hertz, seconds]
    var run = function (self, notes, type, gain, slide) {
      notes.forEach(function (n) {
        self.later(n[0], function () {
          self.tone({ type: type, freq: n[1], freqEnd: n[1] * (slide || 1), dur: n[2], gain: gain });
        });
      });
    };
    sound('thunder', function (vol) {
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 60, dur: 2.6, gain: 0.16 * vol });
      this.later(500, function () { this.noise({ filter: 'lowpass', freq: 180, freqEnd: 50, dur: 2.4, gain: 0.12 * vol }); });
    });
    // the condor, when somebody has its flag
    sound('cry', function (vol) {
      this.tone({ type: 'sawtooth', freq: 1180, freqEnd: 620, dur: 0.9, gain: 0.05 * vol });
      this.tone({ type: 'square', freq: 590, freqEnd: 300, dur: 0.9, gain: 0.025 * vol });
      this.later(260, function () { this.noise({ filter: 'bandpass', freq: 1700, freqEnd: 800, dur: 0.8, gain: 0.05 * vol }); });
      this.later(1000, function () { this.tone({ type: 'sawtooth', freq: 1320, freqEnd: 700, dur: 1.1, gain: 0.045 * vol }); });
    });
    // a puma boat, for a capture
    sound('roar', function (vol) {
      this.tone({ type: 'sawtooth', freq: 130, freqEnd: 58, dur: 1.7, gain: 0.12 * vol });
      this.tone({ type: 'square', freq: 66, freqEnd: 40, dur: 1.7, gain: 0.05 * vol });
      this.noise({ filter: 'lowpass', freq: 800, freqEnd: 160, dur: 1.6, gain: 0.13 * vol });
    });
    // a llama hums when it is thinking about you
    sound('hum', function (vol) {
      this.tone({ type: 'triangle', freq: 190, freqEnd: 230, dur: 0.5, gain: 0.05 * vol });
      this.later(420, function () { this.tone({ type: 'triangle', freq: 230, freqEnd: 176, dur: 0.6, gain: 0.045 * vol }); });
    });
    // the big frog, through the glass; and the little ones, not
    sound('croak', function (vol) {
      for (var i = 0; i < 7; i++) {
        this.later(i * 90, function () {
          this.tone({ type: 'sawtooth', freq: 62, freqEnd: 48, dur: 0.08, gain: 0.1 * vol });
          this.noise({ filter: 'lowpass', freq: 240, dur: 0.07, gain: 0.06 * vol });
        });
      }
    });
    sound('ribbit', function (vol) {
      run(this, [[0, 420, 0.06], [70, 520, 0.09], [260, 430, 0.06], [330, 540, 0.1]], 'square', 0.022 * vol, 1.2);
    });
    // the panpipes: breath and note
    sound('zampona', function (vol) {
      var self = this, tune = [[0, 440], [240, 523], [480, 587], [720, 659], [1080, 587], [1320, 523], [1560, 440], [1920, 392], [2160, 440]];
      tune.forEach(function (n) {
        self.later(n[0], function () {
          self.tone({ type: 'triangle', freq: n[1], freqEnd: n[1] * 0.995, dur: 0.3, gain: 0.045 * vol });
          self.tone({ type: 'sine', freq: n[1] * 2, dur: 0.22, gain: 0.012 * vol });
          self.noise({ filter: 'bandpass', freq: n[1] * 3, dur: 0.12, gain: 0.02 * vol });
        });
      });
    });
    // the brass band: trumpets over a drum, all of it a little sharp
    sound('banda', function (vol) {
      var self = this;
      for (var i = 0; i < 8; i++) {
        (function (k) {
          self.later(k * 240, function () { self.tone({ type: 'sine', freq: k % 2 ? 110 : 74, freqEnd: 50, dur: 0.14, gain: 0.08 * vol }); });
        })(i);
      }
      run(this, [[0, 587, 0.2], [240, 587, 0.1], [360, 659, 0.1], [480, 698, 0.3], [960, 880, 0.2], [1200, 784, 0.1], [1320, 698, 0.1], [1440, 659, 0.4]], 'sawtooth', 0.026 * vol);
      run(this, [[0, 440, 0.2], [480, 523, 0.3], [960, 659, 0.2], [1440, 494, 0.4]], 'square', 0.012 * vol);
    });
    sound('honk', function (vol) {
      run(this, [[0, 392, 0.16], [190, 392, 0.16], [380, 523, 0.16], [570, 659, 0.42]], 'sawtooth', 0.035 * vol);
    });
    sound('whistle', function (vol) {
      this.tone({ type: 'square', freq: 2350, freqEnd: 2500, dur: 0.28, gain: 0.02 * vol });
      this.later(330, function () { this.tone({ type: 'square', freq: 2350, freqEnd: 2450, dur: 0.12, gain: 0.02 * vol }); });
    });
    sound('splash', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1000, freqEnd: 260, dur: 0.5, gain: 0.1 * vol });
      this.later(70, function () { this.noise({ filter: 'highpass', freq: 2400, dur: 0.3, gain: 0.05 * vol }); });
    });
    // your own feet in the lake
    sound('wade', function (vol) {
      this.noise({ filter: 'bandpass', freq: 760, freqEnd: 420, dur: 0.16, gain: 0.045 * vol });
    });
    // ...and on the reeds
    sound('reeds', function (vol) {
      this.noise({ filter: 'highpass', freq: 2600, freqEnd: 1700, dur: 0.09, gain: 0.028 * vol });
      this.tone({ type: 'sine', freq: 96, freqEnd: 70, dur: 0.1, gain: 0.03 * vol });
    });
    sound('shutter', function (vol) {
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.05, gain: 0.08 * vol });
      this.later(90, function () { this.noise({ filter: 'highpass', freq: 2200, dur: 0.07, gain: 0.07 * vol }); });
    });
    sound('cuy', function (vol) {
      run(this, [[0, 1500, 0.08], [100, 1900, 0.1], [240, 1500, 0.07], [330, 2100, 0.14]], 'sine', 0.03 * vol, 1.25);
    });
    sound('ovni', function (vol) {
      this.tone({ type: 'triangle', freq: 180, freqEnd: 720, dur: 1.6, gain: 0.04 * vol });
      this.tone({ type: 'sine', freq: 364, freqEnd: 1460, dur: 1.6, gain: 0.02 * vol });
      this.noise({ filter: 'highpass', freq: 3200, dur: 0.9, gain: 0.02 * vol });
    });
    sound('cheer', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 1300, dur: 1.6, gain: 0.07 * vol });
      for (var i = 0; i < 6; i++) {
        (function (self, k) {
          self.later(k * 130, function () { self.tone({ type: 'sawtooth', freq: 360 + (k * 97) % 260, freqEnd: 520, dur: 0.3, gain: 0.014 * vol }); });
        })(this, i);
      }
    });
    // sunlight arriving, if it made a noise
    sound('sun', function (vol) {
      [523, 659, 784, 1046].forEach(function (f, i) {
        this.later(i * 70, function () { this.tone({ type: 'sine', freq: f, dur: 1.6 - i * 0.2, gain: 0.035 * vol }); });
      }, this);
    });
    sound('radio', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1800, dur: 0.25, gain: 0.03 * vol });
      run(this, [[260, 659, 0.12], [390, 784, 0.12], [520, 988, 0.12], [650, 784, 0.24]], 'square', 0.016 * vol);
    });
    sound('petard', function (vol) {
      this.noise({ filter: 'lowpass', freq: 1800, freqEnd: 200, dur: 0.5, gain: 0.12 * vol });
      this.later(140, function () { this.noise({ filter: 'highpass', freq: 2600, dur: 0.6, gain: 0.05 * vol }); });
    });
  }

  // ================================================================== rigs
  var Rigs = global.Rigs;
  if (Rigs) {
    var child = Rigs.child, point = Rigs.point, clamp = Rigs.clamp, hash = Rigs.hash;
    var wander = Rigs.wander, approach = Rigs.approach, approachAngle = Rigs.approachAngle;
    var CLOTH = ['#ff2f8f', '#ff7d1c', '#12c2bd', '#ffd21f', '#8332d8', '#9ade2c', '#d8203a'];
    var TEAM = { red: '#c4281c', blue: '#0d69ac' }, TEAM_LIGHT = { red: '#ff6a54', blue: '#63c0ff' };
    var REED = { dec: 'totora_reed', dw: 1 }, REEDZ = { dec: 'totora_reedz', dw: 1 };
    var WOOL = { dec: 'totora_wool', dw: 1 }, FEATHER = { dec: 'totora_feather', dw: 1 };
    var AGUAYO = [{ dec: 'totora_aguayo1', dw: 1 }, { dec: 'totora_aguayo2', dw: 1 }, { dec: 'totora_aguayo3', dw: 1 }];
    var dist = function (a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); };
    var flat = function (a, b) { return Math.hypot(a[0] - b[0], a[2] - b[2]); };
    var smooth = function (k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
    var frac = function (x) { return x - Math.floor(x); };
    var lerp = function (a, b, k) { return a + (b - a) * k; };
    // is whoever is looking within ``r`` of ``p``?
    var seen = function (ctx, p, r) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return !!(v && v.eye && dist(v.eye, p) < r);
    };
    // the player nearest to ``p``, if there is one within ``range``
    var nearest = function (ctx, p, range) {
      var list = ctx.players ? ctx.players() : [], best = null, bd = range;
      for (var i = 0; i < list.length; i++) {
        if (!list[i] || !list[i].pos) continue;
        var d = dist(list[i].pos, p);
        if (d < bd) { bd = d; best = list[i]; }
      }
      return best;
    };
    // somebody running with a flag, the nearest to ``at`` within ``range``
    var carrierNear = function (ctx, at, range) {
      var best = null, bd = range;
      (ctx.flagSpots ? ctx.flagSpots() : []).forEach(function (f) {
        if (f.state === 'carried' && f.pos) {
          var d = dist(f.pos, at);
          if (d < bd) { bd = d; best = f; }
        }
      });
      return best;
    };
    // a sound now and then, no oftener than ``every``, only to somebody in earshot
    var say = function (me, ctx, name, t, every, range, vol) {
      if (t - (me.said || -100) < every || !ctx.sound || !seen(ctx, me.at, range)) return false;
      me.said = t; ctx.sound('br_totora_' + name, me.at, vol || 1);
      return true;
    };
    /* The people of the lake are the shared mannequins (static/js/game/
       mannequin.js, through RelayFolk in blackout_relay_rigs.js): bowler
       hats, knitted caps with ear flaps, full skirts, and a cloth on the
       back with the shopping (or a baby llama) in it. */
    var folk = function () { return global.Mannequin && global.RelayFolk ? global.RelayFolk : null; };
    var person = function (pen, f, o, fine) { var F = folk(); return F ? F.person(pen, f, o, fine) : null; };
    // a knitted cap with ear flaps and a tassel
    var chullo = function (pen, f, o) {
      var c = o.hatColour || CLOTH[0], b = o.band || CLOTH[3];
      pen.part(f, 'box', [0, -0.14, 0], [1.62, 0.56, 1.56], c);
      pen.part(f, 'box', [0, -0.36, 0], [1.68, 0.18, 1.62], b);
      pen.part(f, 'box', [0, 0.28, 0], [1.2, 0.36, 1.16], c);
      if (pen.near === false) return;
      pen.part(f, 'box', [0, 0.56, 0], [0.66, 0.24, 0.64], b);
      pen.part(f, 'box', [0, 0.78, 0], [0.32, 0.3, 0.32], c);
      for (var s = -1; s <= 1; s += 2) {
        pen.part(f, 'box', [s * 0.82, -0.78, 0], [0.14, 0.76, 0.7], c);
        pen.part(f, 'box', [s * 0.84, -1.3, 0], [0.1, 0.4, 0.12], b);
      }
    };
    // a full skirt over the hips, layer on layer, flying out as she turns
    var skirt = function (c, fly) {
      return function (pen, B, fr) {
        var P = fr.pelvis || fr.trunk, k = 1 + (fly || 0) * 0.7;
        for (var i = 0; i < 4; i++) {
          var w = (1.9 + i * 0.36) * (i ? k : 1);
          pen.part(P, 'box', [0, -0.1 - i * 0.34 * (1 - (fly || 0) * 0.5), 0], [w, 0.38, w * 0.86],
                   [c, '#fff6e2', c, CLOTH[3]][i]);
        }
      };
    };
    // a cloth tied over the shoulders with something in it
    var bundle = function (c) {
      return function (pen, B, fr) {
        pen.part(fr.trunk, 'box', [0, 1.25, -0.86], [1.5, 1.2, 0.8], c, { dec: 'totora_aguayo1', dw: 1 });
        if (pen.near !== false) pen.part(fr.trunk, 'box', [0.1, 1.62, 0.5], [1.7, 0.2, 0.16], c, { rz: 0.5 });
      };
    };

    /* A head that follows things: the yaw and pitch (from its own rest) that
       look at a world point, held to what a neck can do. */
    var lookAt = function (from, yaw0, target, maxYaw, maxPitch) {
      var dx = target[0] - from[0], dy = target[1] - from[1], dz = target[2] - from[2];
      var a = Math.atan2(dx, dz) - yaw0;
      while (a > Math.PI) a -= TAU;
      while (a < -Math.PI) a += TAU;
      return [clamp(a, -maxYaw, maxYaw), clamp(-Math.atan2(dy, Math.hypot(dx, dz)), -maxPitch, maxPitch)];
    };

    // ------------------------------------------------- the snows all round
    /* Peaks far enough off that walking never brings them nearer: the ring
       is drawn round whoever is looking, at the edge of what they can see. */
    var ROCKS = ['#8a7fa0', '#7d86ac', '#94829a', '#7a7a9c'], FOOT = ['#b98a5c', '#a87f5e', '#8f9a5a', '#c29a62', '#9c8a58'];
    Rigs.register('totora_peaks', function (spec) {
      var list = [], i;
      for (i = 0; i < 24; i++) {
        var big = i % 3 === 0;
        list.push({ a: i / 24 * TAU + (hash(i * 3.1) - 0.5) * 0.14, h: (big ? 175 : 100) + hash(i * 7.7) * (big ? 90 : 60),
                    w: (big ? 230 : 160) + hash(i * 5.3) * 70, r: big ? 1 : 0.92, c: ROCKS[i % 4],
                    t: (hash(i * 9.1) - 0.5) * 0.7, s: hash(i * 2.3) });
      }
      var feet = [];
      for (i = 0; i < 34; i++) feet.push({ a: (i + 0.5) / 34 * TAU, h: 16 + hash(i * 4.7) * 26, w: 130 + hash(i * 8.3) * 50, c: FOOT[i % 5], t: (hash(i * 6.1) - 0.5) * 0.4 });
      var me = { radius: 1e6, at: spec.p, kind: 'totora_peaks' };
      me.draw = function (pen) {
        var eye = pen.eye || [0, 0, 0], far = (pen.r && pen.r.far) || 900;
        var R = Math.min(far * 0.8, 800), k = R / 720;
        for (var i = 0; i < list.length; i++) {
          var m = list[i], d = R * m.r;
          var f = Rigs.frame([spec.p[0] + (eye[0] - spec.p[0]) + Math.sin(m.a) * d, -30, eye[2] + Math.cos(m.a) * d], m.a + m.t, k * m.r);
          var y = 0, tiers = 7;
          for (var j = 0; j < tiers; j++) {
            var u = j / tiers, hh = m.h / tiers * (1.35 - u * 0.7), w = m.w * Math.pow(1 - u, 1.15) + 14;
            var snow = u > 0.42 - m.s * 0.12;
            var off = (hash(m.a * 40 + j) - 0.5) * m.w * 0.12;
            pen.part(f, 'box', [off, y + hh / 2, (hash(m.a * 17 + j) - 0.5) * 16], [w, hh, w * 0.7], snow ? (j % 2 ? '#ffffff' : '#eef6ff') : m.c, { ry: (hash(m.a * 23 + j) - 0.5) * 0.5 });
            if (!snow && j > 0) {
              // snow lying in the gullies below the line
              pen.part(f, 'box', [off + w * 0.22, y + hh * 0.62, -w * 0.3], [w * 0.2, hh * 0.8, 12], '#f4f8ff', { ry: 0.3 });
              pen.part(f, 'box', [off - w * 0.28, y + hh * 0.7, -w * 0.3], [w * 0.13, hh * 0.6, 14], '#f4f8ff', { ry: -0.2 });
            }
            y += hh;
          }
        }
        for (i = 0; i < feet.length; i++) {
          var g = feet[i], q = R * 0.84;
          pen.part(Rigs.frame([eye[0] + Math.sin(g.a) * q, -30, eye[2] + Math.cos(g.a) * q], g.a + g.t, k), 'box', [0, g.h / 2, 0], [g.w, g.h + 30, 60], g.c);
        }
      };
      return me;
    });

    // ------------------------------------------- the storm over the snows
    Rigs.register('totora_storm', function (spec, ctx) {
      var me = { radius: 1e6, at: spec.p, kind: 'totora_storm', last: -1, near: 0 };
      var puffs = [], i;
      for (i = 0; i < 30; i++) {
        var u = hash(i * 3.7), v = hash(i * 7.1);
        var top = v > 0.62;
        puffs.push({ x: (u - 0.5) * (top ? 330 : 210), y: top ? 150 + hash(i * 1.9) * 34 : 40 + v * 160, z: (hash(i * 5.9) - 0.5) * 70,
                     s: (top ? 70 : 62) + hash(i * 2.9) * 46, top: top });
      }
      function strike(t) {
        var slot = Math.floor(t / 4.6), at = hash(slot * 1.3) * 2.6, age = t - slot * 4.6 - at;
        return { on: hash(slot * 7.9) < 0.78 && age >= 0 && age < 0.42, age: age, slot: slot };
      }
      me.update = function (dt, t) {
        var st = ctx.round ? ctx.round() : null;
        me.near = approach(me.near, st && (st.overtime || st.sudden) ? 1 : 0, 0.25, dt);
        var s = strike(t);
        if (s.on && s.slot !== me.last) {
          me.last = s.slot;
          var v = ctx.viewer ? ctx.viewer() : null;
          // it is a long way off: one clap in four gets here, till it comes closer
          if (v && ctx.sound && hash(s.slot * 2.9) < 0.25 + me.near * 0.5) ctx.sound('br_totora_thunder', v.eye, 0.25 + me.near * 0.5);
        }
      };
      me.draw = function (pen, t) {
        var eye = pen.eye || [0, 0, 0], far = (pen.r && pen.r.far) || 900;
        var R = Math.min(far * 0.74, 720) * (1 - me.near * 0.42), k = Math.min(far * 0.74, 720) / 700 * (1 + me.near * 0.25);
        var a = 0.62 + Math.sin(t * 0.004) * 0.12;
        var f = Rigs.frame([eye[0] + Math.sin(a) * R, 46, eye[2] + Math.cos(a) * R], a + Math.PI, k);
        var s = strike(t), lit = s.on ? (Math.sin(s.age * 60) > -0.3 ? 1 : 0.3) : 0, i;
        for (i = 0; i < puffs.length; i++) {
          var p = puffs[i], b = lit && hash(i + s.slot) < 0.4;
          var c = b ? '#f4f4ff' : (p.top ? (i % 2 ? '#f2f4fb' : '#dfe4f2') : (p.y < 90 ? (i % 2 ? '#3b4468' : '#48527a') : '#7d88ae'));
          pen.part(f, 'sph', [p.x + Math.sin(t * 0.03 + i) * 4, p.y, p.z], [p.s * 1.5, p.s * (p.top ? 0.62 : 0.95), p.s * 1.1], c, b ? { m: 'neon' } : null);
        }
        // the bow beside it: it comes and goes with the rain
        var bow = smooth((Math.sin(t * 0.045 + 0.9) + 0.55) * 1.2) * (1 - me.near);
        if (bow > 0.02) {
          var far2 = Math.min(far * 0.76, 760), g = Rigs.frame([eye[0] + Math.sin(a + 0.66) * far2, -34, eye[2] + Math.cos(a + 0.66) * far2], a + 0.66 + Math.PI, far2 / 740), n = 20;
          var HUES = ['#ff4a4a', '#ff9a2a', '#ffe24a', '#58d858', '#3a9aff', '#9a5aff'];
          for (i = 0; i < n; i++) {
            var th = (i + 0.5) / n * Math.PI;
            for (var q = 0; q < 6; q++) {
              var rr = 262 - q * 7;
              pen.part(g, 'box', [Math.cos(th) * rr, Math.sin(th) * rr, 0], [rr * Math.PI / n + 1.5, 7.1, 1], HUES[q], { rz: th + Math.PI / 2, a: 0.34 * bow * Math.min(1, Math.sin(th) * 3), m: 'neon' });
            }
          }
        }
        // the rain under it, in curtains
        for (i = 0; i < 7; i++) {
          pen.part(f, 'box', [-84 + i * 28 + Math.sin(t * 0.3 + i) * 3, 0, 6 + (i % 2) * 8], [27, 110, 5], '#46517c', { a: 0.34, rz: 0.12 });
        }
        if (lit) {
          var x = (hash(s.slot * 3.3) - 0.5) * 150, y = 60, from = point(f, [x, y, -30]);
          for (i = 0; i < 7; i++) {
            x += (hash(s.slot * 5.1 + i) - 0.5) * 34; y -= 17;
            var to = point(f, [x, y, -30]);
            pen.rod(from, to, 2.6 * k, '#ffffff', { m: 'neon' }, 'box');
            if (i === 3) pen.rod(to, point(f, [x + 26, y - 34, -30]), 1.6 * k, '#e8ecff', { m: 'neon' }, 'box');
            from = to;
          }
        }
      };
      return me;
    });

    // ----------------------------------------------- the sun on the water
    Rigs.register('totora_glints', function (spec) {
      var me = { radius: 1e6, at: spec.p, kind: 'totora_glints' };
      var cx = spec.p[0], cz = spec.p[2], hx = spec.hx + 14, hz = spec.hz + 14, STEP = 15, N = 7, cells = {};
      me.draw = function (pen, t) {
        var eye = pen.eye || [cx, 10, cz];
        if (eye[1] < spec.p[1]) return;
        // a lattice of places fixed on the lake; each lights and goes out in its turn
        var i0 = Math.round((eye[0] - cx) / STEP), j0 = Math.round((eye[2] - cz) / STEP);
        for (var i = i0 - N; i <= i0 + N; i++) {
          for (var j = j0 - N; j <= j0 + N; j++) {
            var key = i * 4096 + j, g = cells[key];
            if (!g) {
              var n = i * 57.3 + j * 131.7;
              g = cells[key] = [0.35 + hash(n) * 0.3, hash(n * 1.7) * 9, hash(n * 2.3), hash(n * 0.7), 1.4 + hash(n * 0.9) * 3.4, 0.35 + (hash(n * 3.9) - 0.5) * 0.5, hash(n * 4.3) < 0.3];
            }
            var ph = t * g[0] + g[1], slot = Math.floor(ph), s = Math.sin((ph - slot) * Math.PI);
            if (s < 0.2) continue;
            var x = (i + frac(g[2] + slot * 0.618) - 0.5) * STEP, z = (j + frac(g[3] + slot * 0.381) - 0.5) * STEP;
            if (Math.abs(x) > hx || Math.abs(z) > hz) continue;
            pen.part(Rigs.frame([cx + x, spec.p[1] + 0.03, cz + z], g[5], 1), 'box', [0, 0, 0], [g[4] * s, 0.02, 0.22], g[6] ? '#fff6cc' : '#dff6ff', { m: 'neon', a: 0.72 * s });
          }
        }
      };
      return me;
    });

    // ------------------------------------------------- the condors' heads
    Rigs.register('totora_condorhead', function (spec, ctx) {
      var yaw0 = spec.yaw || 0, me = { radius: 60, at: spec.p, kind: 'totora_condorhead', y: 0, p: 0, open: 0,
                                       cry: -100, blinkAt: 0 };
      me.update = function (dt, t) {
        var c = carrierNear(ctx, spec.p, 330), a;
        if (c) a = lookAt(spec.p, yaw0, c.pos, 1.5, 0.7);
        else a = [Math.sin(t * 0.21 + yaw0) * 0.7, 0.12 + Math.sin(t * 0.33) * 0.1];
        me.watching = !!c;
        me.y = approachAngle(me.y, a[0], c ? 3 : 1, dt);
        me.p = approach(me.p, a[1], 2.4, dt);
        me.open = approach(me.open, t - me.cry < 1.6 ? 1 : 0, 9, dt);
      };
      me.event = function (kind, msg) {
        if (kind === 'flag_take' && msg && msg.team === spec.team) {
          me.cry = Rigs.clock();
          if (ctx.sound) ctx.sound('br_totora_cry', spec.p, 3);
        }
      };
      me.draw = function (pen, t) {
        var root = Rigs.frame(spec.p, yaw0, spec.s || 1);
        var SKIN = '#e07a5c', DARK = '#7c3a30', IVORY = '#ffeeb8';
        // the bare neck, up out of the ruff in three links that share the turn
        var f = child(root, [0, 0, 0], 0, me.y * 0.3, 0);
        pen.part(f, 'box', [0, 0.9, 0], [4.4, 3.0, 4.4], '#c8604a');
        f = child(f, [0, 2.2, 0.3], me.p * 0.3, me.y * 0.3, 0);
        pen.part(f, 'box', [0, 0.7, 0], [4.0, 2.6, 4.0], '#d86c52');
        f = child(f, [0, 2.0, 0.4], 0, me.y * 0.4, 0);
        pen.part(f, 'box', [0, 0.4, -0.1], [4.6, 2.6, 4.4], SKIN);
        var h = child(f, [0, 0.8, 0.4], me.p * 0.7, 0, 0);
        pen.part(h, 'box', [0, 1.4, 1.4], [6.2, 5.0, 7.4], SKIN);
        pen.part(h, 'box', [0, 4.5, 2.4], [1.5, 1.9, 6.0], '#b8302c');
        pen.part(h, 'box', [0, 5.3, 4.2], [1.3, 1.6, 2.4], '#d8423a');
        pen.part(h, 'box', [0, 1.7, 5.4], [4.2, 3.4, 1.8], DARK);
        pen.part(h, 'box', [0, 1.8, 7.8], [3.2, 2.6, 4.0], IVORY);
        pen.part(h, 'box', [0, 0.6, 10.2], [2.6, 3.8, 1.8], IVORY);
        pen.part(h, 'box', [0, -1.7, 10.4], [1.7, 1.6, 1.2], '#ffd98a');
        var jaw = child(h, [0, 0.1, 5.0], me.open * 0.5, 0, 0);
        pen.part(jaw, 'box', [0, -0.5, 2.0], [2.8, 1.1, 4.2], '#f0d08c');
        if (me.open > 0.1) pen.part(jaw, 'box', [0, 0.15, 1.7], [1.8, 0.3, 3.4], '#d83a4a');
        var blink = (t * 0.27 + yaw0) % 1 > 0.97 ? 0.15 : 1;
        for (var s = -1; s <= 1; s += 2) {
          pen.part(h, 'box', [s * 3.15, 2.4, 3.0], [0.3, 2.0, 2.2], '#2a1a14');
          pen.part(h, 'box', [s * 3.34, 2.4, 3.1], [0.2, 1.4 * blink, 1.5], me.watching ? '#ff4a1a' : '#ffb81f', { m: 'neon' });
          pen.part(h, 'box', [s * 3.46, 2.4, 3.3], [0.14, 1.0 * blink, 0.7], '#1a0f0a');
          pen.part(h, 'box', [s * 3.2, 3.8, 2.9], [0.8, 0.6, 3.0], DARK);
          pen.part(h, 'box', [s * 2.2, -1.6, 2.2], [1.5, 1.9, 2.6], '#c85a48');
        }
      };
      return me;
    });

    // ----------------------------------------- the puma boats' figureheads
    /* A puma of woven reeds, looking down its nose.  ``o``: open (the jaw,
       0..1), hot (somebody has a flag), look (the pupils), eye (their
       colour), fine (whiskers and all). */
    var pumaHead = function (pen, h, o) {
      var G = '#ffbd2e', L = '#ffd96a', D = '#d8881a', W = '#fff4d2', k, w;
      pen.part(h, 'box', [0, 0.6, -1.4], [8.6, 7.6, 6.0], G, REED);
      pen.part(h, 'box', [0, 1.4, 2.2], [7.8, 6.2, 3.6], L, REED);
      pen.part(h, 'box', [0, -0.6, 5.0], [5.2, 3.0, 3.4], W, REED);
      pen.part(h, 'box', [0, 1.0, 5.6], [2.4, 1.2, 2.8], '#d84a3a');
      var jaw = child(h, [0, -2.2, 1.6], (o.open || 0) * 0.62, 0, 0);
      pen.part(jaw, 'box', [0, -0.7, 2.2], [4.8, 1.4, 5.2], L, REED);
      pen.part(jaw, 'box', [0, 0.1, 2.2], [3.6, 0.4, 4.4], '#c8283a');
      for (k = -1; k <= 1; k += 2) {
        pen.part(h, 'box', [k * 1.8, -2.6, 6.0], [0.8, 1.9, 0.8], '#fffbe8');
        pen.part(h, 'box', [k * 3.4, 5.0, -1.6], [2.6, 2.6, 1.6], D, REED);
        pen.part(h, 'box', [k * 2.3, 2.6, 4.1], [2.4, 1.9, 0.5], '#2a1608');
        pen.part(h, 'box', [k * 2.3, 2.6, 4.4], [1.9, 1.4, 0.3], o.hot ? '#ff5a1a' : (o.eye || '#7dff5a'), { m: 'neon' });
        pen.part(h, 'box', [k * 2.3 + (o.look || 0) * 0.4, 2.6, 4.6], [0.6, 1.3, 0.2], '#140a04');
        pen.part(h, 'box', [k * 2.4, 4.0, 4.1], [2.8, 0.7, 0.8], D);
        if (o.fine === false) continue;
        pen.part(jaw, 'box', [k * 1.7, 0.7, 4.2], [0.7, 1.5, 0.7], '#fffbe8');
        pen.part(h, 'box', [k * 3.4, 4.9, -0.7], [1.5, 1.5, 0.4], '#ff8ab0');
        for (w = 0; w < 3; w++) {
          pen.part(h, 'box', [k * 4.4, -0.4 - w * 0.7, 5.2], [4.2, 0.16, 0.16], '#fff6dc', { rz: k * (0.12 - w * 0.12), ry: -k * 0.35 });
          pen.part(h, 'box', [k * 4.36, 2.2 - w * 1.9, -1.6], [0.2, 0.7, 3.6], '#a8601a');
        }
      }
      pen.part(h, 'box', [0, 4.7, 0.4], [3.4, 0.7, 5.2], D);
    };
    Rigs.register('totora_pumahead', function (spec, ctx) {
      var yaw0 = spec.yaw || 0, me = { radius: 60, at: spec.p, kind: 'totora_pumahead', y: 0, p: 0, open: 0.25, roar: -100 };
      me.update = function (dt, t) {
        var c = carrierNear(ctx, spec.p, 260), a;
        if (c) a = lookAt(spec.p, yaw0, c.pos, 1.3, 0.8);
        else a = [Math.sin(t * 0.17) * 0.22, 0.1 + Math.sin(t * 0.4) * 0.06];
        me.watching = !!c;
        me.y = approachAngle(me.y, a[0], c ? 2.4 : 1, dt);
        me.p = approach(me.p, a[1], 2, dt);
        me.open = approach(me.open, t - me.roar < 2.2 ? 1 : 0.28, 6, dt);
      };
      me.event = function (kind, msg) {
        if (kind === 'flag_capture' && msg && msg.team === spec.team) {
          me.roar = Rigs.clock();
          if (ctx.sound) ctx.sound('br_totora_roar', spec.p, 3);
        }
      };
      me.draw = function (pen) {
        var f = Rigs.frame(spec.p, yaw0 + me.y, spec.s || 1);
        pumaHead(pen, child(f, [0, 0, 0], me.p, 0, 0), { open: me.open, hot: me.watching, look: me.y });
      };
      return me;
    });

    // -------------------------------------------- the wind tower's rotor
    Rigs.register('totora_windmill', function (spec) {
      var R0 = spec.r || 10, seed = spec.seed || 0;
      var me = { radius: R0 + 6, at: spec.p, kind: 'totora_windmill' };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        // the gusts: it gathers way and loses it, and never quite stops
        var a = t * 0.85 + Math.sin(t * 0.19 + seed) * 1.5 + Math.sin(t * 0.47 + seed * 3) * 0.5;
        pen.part(f, 'box', [0, 0, -1.6], [2.2, 2.0, 4.6], '#ffbd2e', REED);
        pen.part(f, 'box', [0, 1.5, -1.8], [1.4, 1.0, 3.0], '#e8981e', REED);
        // the vane at the back: a swallow's tail
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 0.7, 0.7, -5.2], [0.3, 2.6, 3.4], '#ff2f8f', { ry: s * 0.28, rx: -0.3, dec: 'totora_feather', dw: 1 });
        var h = child(f, [0, 0, 1.2], 0, 0, a);
        pen.part(h, 'box', [0, 0, 0], [2.0, 2.0, 1.4], '#d8203a');
        pen.part(h, 'box', [0, 0, 0.9], [1.1, 1.1, 0.8], '#ffd21f', { rz: Math.PI / 4 });
        for (var i = 0; i < 6; i++) {
          var b = child(h, [0, 0, 0], 0, 0, i * TAU / 6);
          pen.part(b, 'box', [0, R0 * 0.5, 0], [0.34, R0, 0.34], '#8f5c34');
          var c = CLOTH[i % 6], o = AGUAYO[i % 3];
          for (var k = 0; k < 3; k++) {
            var w = 1.7 + k * 0.8, u = R0 * (0.3 + k * 0.24);
            pen.part(b, 'box', [w * 0.5 + 0.1, u, -0.12 - k * 0.02], [w, R0 * 0.23, 0.14], c, { ry: 0.34, dec: o.dec, dw: 1 });
          }
          pen.part(b, 'box', [0, R0 + 0.2, 0], [0.7, 0.7, 0.5], '#ffffff');
        }
      };
      return me;
    });

    // ------------------------------------------------ the heron's neck
    /* A toy bird over a glass of water, the size of a crane: it leans, and
       leans, and dips, and comes up with something. */
    Rigs.register('totora_heron', function (spec, ctx) {
      var me = { radius: 40, at: spec.p, kind: 'totora_heron' }, PERIOD = 11, dipped = -1;
      var CATCH = ['fish', 'boot', 'fish', 'nothing', 'fish', 'hat', 'nothing'];
      var bend = function (t) {
        var u = frac((t + (spec.seed || 0) * 2.7) / PERIOD);
        if (u < 0.55) return 0.06 * Math.sin(u * 34) * (u / 0.55) + smooth(u / 0.55) * 0.34;   // leaning, thinking about it
        if (u < 0.62) return lerp(0.34, 1, smooth((u - 0.55) / 0.07));
        if (u < 0.7) return 1;
        return lerp(1, 0, smooth((u - 0.7) / 0.16));
      };
      me.update = function (dt, t) {
        var slot = Math.floor((t + (spec.seed || 0) * 2.7) / PERIOD), u = frac((t + (spec.seed || 0) * 2.7) / PERIOD);
        if (u > 0.62 && u < 0.7 && slot !== dipped) { dipped = slot; if (seen(ctx, spec.p, 90) && ctx.sound) ctx.sound('br_totora_splash', spec.p, 0.6); }
      };
      me.draw = function (pen, t) {
        var k = bend(t), n = 6, i;
        var UP = [0.62, -0.3, -0.55, -0.35, 0.2, 0.5], DOWN = [0.95, 0.34, 0.3, 0.34, 0.36, 0.3];
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        for (i = 0; i < n; i++) {
          f = child(f, [0, i ? 2.7 : 0, 0], lerp(UP[i], DOWN[i], k), 0, 0);
          var w = 2.3 - i * 0.2;
          pen.part(f, 'box', [0, 1.3, 0], [w, 3.1, w], i % 2 ? '#d8e4fa' : '#b8c8ec', FEATHER);
        }
        var h = child(f, [0, 2.9, 0], lerp(0.95, 0.55, k), 0, 0);
        pen.part(h, 'box', [0, 0.5, 0.4], [2.2, 2.0, 3.0], '#eef4ff', FEATHER);
        pen.part(h, 'box', [0, 1.3, -0.8], [2.3, 0.8, 2.6], '#26304c');
        pen.part(h, 'box', [0, 1.2, -3.0], [0.4, 0.3, 3.0], '#26304c', { rx: 0.3 });
        pen.part(h, 'box', [0, 0.35, 4.6], [0.9, 0.8, 5.8], '#ffb52e');
        pen.part(h, 'box', [0, -0.2 - (k > 0.5 ? 0.35 : 0), 4.2], [0.8, 0.4, 5.0], '#e8901e', { rx: k > 0.5 ? 0.16 : 0 });
        for (var s = -1; s <= 1; s += 2) {
          pen.part(h, 'box', [s * 1.14, 0.75, 1.2], [0.16, 0.8, 0.8], '#ffe14a', { m: 'neon' });
          pen.part(h, 'box', [s * 1.22, 0.75, 1.35], [0.12, 0.45, 0.4], '#14101a');
        }
        // what it came up with
        var u = frac((t + (spec.seed || 0) * 2.7) / PERIOD), what = CATCH[Math.floor((t + (spec.seed || 0) * 2.7) / PERIOD) % CATCH.length];
        if (u > 0.68 && u < 0.97) {
          var g = child(h, [0, -0.2, 6.6], 0, 0, Math.sin(t * 16) * 0.25);
          if (what === 'fish') {
            pen.part(g, 'box', [0, 0, 0], [2.6, 1.0, 0.5], '#ff8a4a', { dec: 'totora_scale', dw: 1 });
            pen.part(g, 'box', [1.7, 0, 0], [0.8, 1.3, 0.3], '#ffd21f');
          } else if (what === 'boot') {
            pen.part(g, 'box', [0, -0.5, 0], [0.9, 1.8, 0.9], '#3a4a2a'); pen.part(g, 'box', [0.6, -1.3, 0], [2.0, 0.7, 0.9], '#3a4a2a');
          } else if (what === 'hat') {
            pen.part(g, 'box', [0, -0.3, 0], [2.4, 0.2, 2.4], '#2a2226'); pen.part(g, 'box', [0, 0.1, 0], [1.4, 0.9, 1.4], '#2a2226');
          }
        }
      };
      return me;
    });

    // ====================================================== the llamas
    /* Blocks of wool.  ``o``: coat, face, ear (the pitch of the ears: up at
       a noise, back when it has had enough of you), turn and nod (the head),
       chew (-1..1, the jaw going round), lie (0..1), shades, tassels. */
    var LCOATS = [['#fff6e4', '#f0dfc0'], ['#c98a4e', '#f4e6cc'], ['#5a4334', '#3c2c24'], ['#e8c89a', '#fff2dc'],
                  ['#9a9aa4', '#d8d8de'], ['#f7ecd8', '#6a4a34']];
    var llamaHead = function (pen, h, o) {
      var c = o.coat || LCOATS[0][0], d = o.face || c, M = '#4a3a34', near = pen.near !== false;
      pen.part(h, 'box', [0, 0.35, 0.2], [1.15, 1.15, 1.5], c, WOOL);
      pen.part(h, 'box', [0, 0.12, 1.25], [0.78, 0.72, 1.0], d);
      pen.part(h, 'box', [0, 0.22, 1.78], [0.66, 0.44, 0.14], M);
      // the jaw goes round, not up and down
      pen.part(h, 'box', [(o.chew || 0) * 0.16, -0.32 - Math.abs(o.chew || 0) * 0.08, 1.12], [0.62, 0.3, 1.0], d);
      pen.part(h, 'box', [0, 1.0, 0.25], [0.95, 0.5, 1.0], c, WOOL);
      for (var s = -1; s <= 1; s += 2) {
        var e = child(h, [s * 0.4, 0.95, -0.35], (o.ear || 0) * -1.1, 0, -s * 0.22);
        pen.part(e, 'box', [0, 0.45, 0], [0.3, 0.95, 0.22], c);
        pen.part(e, 'box', [-s * 0.08, 1.0, 0], [0.24, 0.45, 0.2], c, { rz: s * 0.4 });
        if (near) pen.part(e, 'box', [0, 0.48, 0.11], [0.15, 0.7, 0.05], '#ff9fb2');
        if (o.tassels !== false) {
          pen.part(e, 'box', [s * 0.2, 0.05, 0], [0.24, 0.24, 0.24], CLOTH[(o.k || 0) % 7]);
          if (near) pen.part(e, 'box', [s * 0.24, -0.26, 0], [0.16, 0.42, 0.16], CLOTH[((o.k || 0) + 3) % 7]);
        }
        if (!o.shades) {
          pen.part(h, 'box', [s * 0.58, 0.48, 0.55], [0.1, 0.34, 0.36], '#181216');
          if (near) {
            pen.part(h, 'box', [s * 0.62, 0.56, 0.62], [0.06, 0.12, 0.12], '#ffffff');
            pen.part(h, 'box', [s * 0.62, 0.7, 0.58], [0.12, 0.08, 0.5], '#181216');
          }
        }
      }
      if (o.shades) {
        pen.part(h, 'box', [0, 0.52, 1.0], [1.36, 0.16, 0.12], '#ff2f8f');
        for (s = -1; s <= 1; s += 2) {
          pen.part(h, 'box', [s * 0.36, 0.42, 1.04], [0.56, 0.46, 0.12], '#1a1a2e', { m: 'metal' });
          pen.part(h, 'box', [s * 0.3, 0.5, 1.11], [0.16, 0.1, 0.03], '#9fe8ff', { m: 'neon' });
          pen.part(h, 'box', [s * 0.66, 0.52, 0.45], [0.08, 0.12, 1.1], '#ff2f8f');
        }
      }
    };
    // one a long way off: eleven blocks, and you would still know it anywhere
    var farLlama = function (pen, f, o) {
      var c = o.coat, y = o.lie ? 1.3 : 3.9;
      if (!o.lie) for (var i = 0; i < 4; i++) pen.part(f, 'box', [i % 2 ? 0.72 : -0.72, 1.5, i < 2 ? 1.4 : -1.5], [0.7, 3.0, 0.8], i ? o.belly : c);
      pen.part(f, 'box', [0, y, 0], [2.4, 2.3, 4.9], c);
      pen.part(f, 'box', [0, y + 0.3, -0.1], [2.6, 1.8, 2.3], CLOTH[o.k % 7]);
      var n = child(f, [0, y + 0.7, 2.0], 0.14, o.turn * 0.8, 0);
      pen.part(n, 'box', [0, 1.6, 0], [1.25, 4.0, 1.25], c);
      pen.part(n, 'box', [0, 3.9, 0.5], [1.1, 1.2, 2.2], c);
      pen.part(n, 'box', [0, 5.0, -0.1], [1.1, 1.3, 0.3], c);
    };
    var llama = function (pen, f, o) {
      var c = o.coat || LCOATS[0][0], d = o.belly || LCOATS[0][1], lie = o.lie || 0, near = pen.near !== false;
      var legs = [[0.72, 1.45], [-0.72, 1.45], [0.72, -1.5], [-0.72, -1.5]], i;
      var by = lerp(3.95, 1.35, smooth(lie)) + (o.bob || 0);
      var b = child(f, [0, by, 0], o.pitch || 0, 0, o.roll || 0);
      if (lie < 0.6) {
        for (i = 0; i < 4; i++) {
          var sw = (o.legs ? o.legs[i] : 0), L = child(b, [legs[i][0], -0.7, legs[i][1]], sw, 0, 0), len = by - 0.7;
          pen.part(L, 'box', [0, -len * 0.26, 0], [0.82, len * 0.56, 0.92], c, WOOL);
          pen.part(L, 'box', [0, -len * 0.72, 0], [0.42, len * 0.56, 0.44], d);
          pen.part(L, 'box', [0, -len + 0.14, 0.08], [0.5, 0.28, 0.6], '#3a2c28');
        }
      } else {
        for (i = 0; i < 4; i++) pen.part(f, 'box', [legs[i][0] * 1.15, 0.35, legs[i][1] + 0.2], [0.6, 0.6, 1.7], d);
      }
      pen.part(b, 'box', [0, 0, 0], [2.3, 2.3, 4.5], c, WOOL);
      pen.part(b, 'box', [0, 0.12, 1.5], [2.42, 2.2, 1.8], c, WOOL);
      pen.part(b, 'box', [0, 0.18, -1.7], [2.4, 2.1, 1.6], c, WOOL);
      pen.part(b, 'box', [0, -1.0, 0.1], [1.9, 0.7, 3.6], d, WOOL);
      pen.part(b, 'box', [0, 0.7, -2.7], [0.8, 1.2, 0.6], d, { rx: 0.25 + Math.sin((o.t || 0) * 2.3 + (o.k || 0)) * 0.12, dec: 'totora_wool', dw: 1 });
      if (o.blanket !== null) {
        var bl = o.blanket || CLOTH[(o.k || 0) % 7];
        pen.part(b, 'box', [0, 0.32, -0.1], [2.62, 1.8, 2.3], bl, AGUAYO[(o.k || 0) % 3]);
        for (var s = -1; s <= 1; s += 2) {
          for (i = 0; near && i < 4; i++) pen.part(b, 'box', [s * 1.32, -0.78, -0.95 + i * 0.58], [0.18, 0.44, 0.24], CLOTH[((o.k || 0) + i) % 7]);
        }
      }
      // the neck: three blocks, a ruff of pompoms round the bottom of it
      var n = child(b, [0, 0.7, 1.95], lerp(0.16, 0.08, lie) + (o.reach || 0), (o.turn || 0) * 0.35, 0);
      pen.part(n, 'box', [0, 0.8, 0], [1.42, 2.2, 1.4], c, WOOL);
      if (o.tassels !== false) for (i = 0; near && i < 5; i++) pen.part(n, 'box', [-0.7 + i * 0.35, 0.35 - (i % 2) * 0.12, 0.78], [0.3, 0.34, 0.24], CLOTH[(i + (o.k || 0)) % 7]);
      n = child(n, [0, 1.8, 0], -(o.reach || 0) * 0.3 - 0.06, (o.turn || 0) * 0.3, 0);
      pen.part(n, 'box', [0, 0.8, 0], [1.18, 2.0, 1.16], c, WOOL);
      var h = child(n, [0, 1.85, 0.1], (o.nod || 0) - (o.reach || 0) * 0.5, (o.turn || 0) * 0.45, o.tilt || 0);
      llamaHead(pen, h, o);
      return h;
    };

    /* A llama stood (or lying) where the map put it -- it is solid, so it is
       cover -- chewing, humming, minding its own business until somebody
       runs by with a flag.  Then every llama on the lake looks round.  Stand
       too close to one for long enough and it lets you know. */
    Rigs.register('totora_llama', function (spec, ctx) {
      var k = spec.k || 0, coat = LCOATS[(spec.coat !== undefined ? spec.coat : k) % LCOATS.length];
      var yaw0 = spec.yaw || 0, me = { radius: 14, at: spec.p, kind: 'totora_llama', blocks: true, turn: 0, nod: 0, ear: 0,
                                       startle: -100, spat: -100, close: 0 };
      var head = [spec.p[0] + Math.sin(yaw0) * 2.4, spec.p[1] + (spec.lie ? 5.4 : 8.0), spec.p[2] + Math.cos(yaw0) * 2.4];
      me.update = function (dt, t) {
        var who = carrierNear(ctx, spec.p, 150), stare = !!who, target = null;
        if (!who) {
          var p = nearest(ctx, spec.p, 24);
          if (p) target = p.pos;
          me.close = p && dist(p.pos, spec.p) < 8 ? me.close + dt : Math.max(0, me.close - dt);
          if (me.close > 3.5 && t - me.spat > 9) { me.spat = t; me.spitAt = [p.pos[0], p.pos[1] + 4.6, p.pos[2]]; say(me, ctx, 'splash', t, 0, 40, 0.35); }
        } else target = who.pos;
        var a = target ? lookAt(head, yaw0, [target[0], target[1] + 4, target[2]], 1.9, 0.6) :
          [Math.sin(t * 0.23 + k * 2.1) * 0.8, Math.sin(t * 0.31 + k) * 0.14 + 0.05];
        me.turn = approachAngle(me.turn, a[0], stare ? 5 : 1.6, dt);
        me.nod = approach(me.nod, a[1], 3, dt);
        me.stare = stare;
        var shot = t - me.startle < 1.4;
        me.ear = approach(me.ear, me.close > 2.4 ? 1 : (stare || shot ? -0.25 : 0.15 + Math.sin(t * 0.7 + k) * 0.12), 6, dt);
        if (!stare) say(me, ctx, 'hum', t + k * 3.7, 17 + k * 2.3, 34, 0.7);
      };
      me.event = function (kind, msg) {
        var from = msg && (msg.from || msg.p || msg.pos);
        if (kind === 'shot' && from && dist(from, spec.p) < 60) me.startle = Rigs.clock();
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, yaw0, spec.s || 1), hop = Math.max(0, 1 - (t - me.startle) / 0.4), d = pen.away(spec.p);
        if (d > 420) return;
        if (d > 95) { farLlama(pen, f, { coat: coat[0], belly: coat[1], lie: spec.lie, k: k, turn: me.turn }); return; }
        pen.near = d < 60;
        var h = llama(pen, f, { coat: coat[0], face: coat[1], belly: coat[1], k: k, t: t, lie: spec.lie ? 1 : 0, turn: me.turn, nod: me.nod,
                                ear: me.ear, chew: me.stare ? 0 : Math.sin(t * 4.2 + k), shades: spec.shades, bob: hop * 0.5,
                                roll: me.stare ? 0 : Math.sin(t * 0.8 + k) * 0.02 });
        var u = (t - me.spat) / 0.5;
        if (u >= 0 && u < 1.4 && me.spitAt) {
          var a = point(h, [0, 0, 1.9]), q = me.spitAt, v = Math.min(u, 1);
          for (var i = 0; i < 4; i++) {
            var w = clamp(v - i * 0.07, 0, 1);
            if (u < 1) pen.part(Rigs.frame([lerp(a[0], q[0], w), lerp(a[1], q[1], w) + Math.sin(w * Math.PI) * 0.8, lerp(a[2], q[2], w)], t * 9 + i, 1), 'box', [0, 0, 0], [0.4 - i * 0.07, 0.4 - i * 0.07, 0.4 - i * 0.07], '#a8d048');
          }
        }
      };
      return me;
    });

    // the head of the llama tower, chewing for the whole village
    Rigs.register('totora_llamahead', function (spec, ctx) {
      var yaw0 = spec.yaw || 0, me = { radius: 30, at: spec.p, kind: 'totora_llamahead', turn: 0, nod: 0 };
      me.update = function (dt, t) {
        var c = carrierNear(ctx, spec.p, 330), a = c ? lookAt(spec.p, yaw0, c.pos, 1.5, 0.6) : [Math.sin(t * 0.16 + yaw0) * 0.6, 0.06];
        me.turn = approachAngle(me.turn, a[0], c ? 3 : 1, dt); me.nod = approach(me.nod, a[1], 2, dt); me.c = !!c;
      };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, yaw0, spec.s || 3), near = pen.near;
        pen.near = true;
        pen.part(f, 'box', [0, 0.1, 0], [1.6, 0.9, 1.6], '#fff6e2', WOOL);
        llamaHead(pen, child(f, [0, 0.7, 0.2], me.nod, me.turn, 0), { coat: '#fff6e2', face: '#f1dcb4', k: 1, ear: me.c ? -0.2 : 0.1 + Math.sin(t * 0.9) * 0.1, chew: me.c ? 0 : Math.sin(t * 2.2) });
        pen.near = near;
      };
      return me;
    });

    /* An egg in the condor's nest, and who is in it.  Once in a while the
       lid comes up and somebody looks out.  When the flag goes, the lid
       stays up. */
    Rigs.register('totora_egg', function (spec, ctx) {
      var yaw0 = spec.yaw || 0, seed = spec.seed || 0, me = { radius: 10, at: spec.p, kind: 'totora_egg', blocks: true, up: 0, turn: 0 };
      me.update = function (dt, t) {
        var mine = (ctx.flagSpots ? ctx.flagSpots() : []).filter(function (f) { return f.team === spec.team; })[0];
        var gone = !!(mine && mine.state !== 'home'), peek = frac(t / 23 + seed * 0.17) < 0.2, a = 0;
        me.up = approach(me.up, gone || peek ? 1 : 0, 4, dt);
        if (gone && mine.pos) a = lookAt(spec.p, yaw0, mine.pos, 2.6, 0.5)[0];
        else { var p = nearest(ctx, spec.p, 20); a = p ? lookAt(spec.p, yaw0, p.pos, 2.6, 0.5)[0] : Math.sin(t * 0.9 + seed) * 1.2; }
        me.turn = approachAngle(me.turn, a, 5, dt);
        me.gone = gone;
        if (gone && me.up > 0.8) say(me, ctx, 'cuy', t + seed, 4.5, 40, 0.5);
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 190) return;
        var u = me.up, f = Rigs.frame([spec.p[0], spec.p[1], spec.p[2]], yaw0, 1), shake = me.gone ? Math.sin(t * 26) * 0.04 : 0, s;
        var lid = child(f, [0, u * 1.9, -0.3 * u], -0.5 * u + shake, me.turn * u * 0.6, 0);
        pen.part(lid, 'box', [0, 0.35, 0], [2.8, 0.8, 2.8], '#fdf6e4'); pen.part(lid, 'box', [0, 0.95, 0], [1.7, 0.5, 1.7], '#f4ead2');
        for (s = 0; s < 5; s++) pen.part(lid, 'box', [-1.1 + s * 0.55, -0.12, 1.3], [0.34, 0.3, 0.2], '#fdf6e4', { rz: 0.78 });
        if (u < 0.05) return;
        var h = child(f, [0, -1.3 + u * 1.75, 0], 0, me.turn, 0);
        pen.part(h, 'box', [0, 0, 0], [1.7, 1.9, 1.6], '#a89a94', WOOL); pen.part(h, 'box', [0, 0.95, 0.05], [1.5, 0.5, 1.4], '#c0b2aa', WOOL);
        pen.part(h, 'box', [0, 0.1, 0.95], [0.66, 0.5, 0.7], '#3a3034'); pen.part(h, 'box', [0, -0.25, 0.9], [0.56, 0.2 + (me.gone ? Math.abs(Math.sin(t * 9)) * 0.3 : 0), 0.5], '#ff8a7a');
        for (s = -1; s <= 1; s += 2) { pen.part(h, 'box', [s * 0.5, 0.45, 0.8], [0.46, 0.5, 0.12], '#ffffff'); pen.part(h, 'box', [s * 0.48, 0.45, 0.87], [0.24, 0.34, 0.08], '#141014'); }
      };
      return me;
    });

    // ====================================================== the people
    // what somebody wears, from a number: hat, skirt, the cloth on the back
    var looks = function (seed, fly) {
      var a = hash(seed * 3.7 + 0.3), b = hash(seed * 5.1 + 1.7), c = CLOTH[Math.floor(hash(seed * 7.3) * 7)];
      var o = { kit: [] };
      if (a < 0.42) { o.hat = 'bowler'; o.hatColour = ['#3a2620', '#241c1e', '#6a4a30', '#8c1c35'][Math.floor(b * 4)]; o.band = '#141012'; }
      else if (a < 0.84) { o.hat = chullo; o.hatColour = c; o.band = CLOTH[Math.floor(hash(seed * 9.1) * 7)]; }
      else { o.hat = 'sunhat'; o.hatColour = '#ffe9a8'; o.band = c; }
      if (a < 0.42 || b < 0.3) o.kit.push(skirt(c, fly));
      if (hash(seed * 11.3) < 0.42) o.kit.push(bundle(CLOTH[Math.floor(hash(seed * 13.7) * 7)]));
      return o;
    };
    // things to hold
    var PIPES = function (pen, h) {
      for (var i = 0; i < 6; i++) pen.part(h, 'box', [-0.5 + i * 0.2, 0.2 - (0.9 - i * 0.13) * 0.5 + 0.35, 0.28], [0.18, 0.9 - i * 0.13, 0.18], i % 2 ? '#ffd25c' : '#e8981e');
      if (pen.near !== false) pen.part(h, 'box', [0, 0.3, 0.39], [1.3, 0.12, 0.06], '#d8203a');
    };
    var MALLET = function (pen, h) {
      pen.part(h, 'box', [0, 0.1, 0.7], [0.16, 0.16, 1.7], '#b98350'); pen.part(h, 'box', [0, 0.1, 1.5], [0.6, 1.1, 0.6], '#5d3a20');
    };
    var SPOON = function (pen, h) { pen.part(h, 'box', [0, -0.5, 0.35], [0.14, 1.9, 0.14], '#b98350', { rx: 0.35 }); };
    var SPINDLE = function (pen, h, o) {
      pen.part(h, 'box', [0, -0.9, 0.2], [0.04, 1.8, 0.04], '#fff6e2');
      pen.part(h, 'box', [0, -1.9, 0.2], [0.14, 0.9, 0.14], '#8f5c34', { ry: (o.t || 0) * 12 });
      pen.part(h, 'box', [0, -1.7, 0.2], [0.5, 0.36, 0.5], '#fff6e2', { ry: (o.t || 0) * 12 });
    };
    var CUP = function (pen, h) { pen.part(h, 'box', [0, 0.15, 0.25], [0.5, 0.5, 0.5], '#d99a4a'); };

    /* Somebody at work: ``job`` says what at.  They look up at whoever comes
       by, and all of them stop for a capture. */
    Rigs.register('totora_vendor', function (spec, ctx) {
      var seed = spec.seed || 0, job = spec.job || 'sell', L = looks(seed), me = { radius: 10, at: spec.p, kind: 'totora_vendor', turn: 0, party: -100 };
      me.update = function (dt, t) {
        var p = nearest(ctx, spec.p, 20), a = 0;
        if (p && job !== 'weave') a = lookAt([spec.p[0], spec.p[1] + 5, spec.p[2]], spec.yaw || 0, [p.pos[0], p.pos[1] + 5, p.pos[2]], 1.1, 0.4)[0];
        me.turn = approach(me.turn, a, 4, dt);
        me.met = !!p;
        if (job === 'pipes') say(me, ctx, 'zampona', t, 9, 46, 0.7);
      };
      me.event = function (kind) { if (kind === 'flag_capture') me.party = Rigs.clock(); };
      me.draw = function (pen, t) {
        var M = global.Mannequin;
        if (!M) return;
        var d = pen.away(spec.p);
        if (d > 180) return;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), o = M.idle(t, seed), k = t + seed * 3;
        if (t - me.party < 6) o = M.cheer(t, seed);
        else if (job === 'sell') {
          var u = frac(k / 7);
          if (me.met && u < 0.5) o = M.merge(o, M.wave ? { ra: -2.5 + Math.sin(t * 9) * 0.25, rx: 0.25 + Math.sin(t * 9) * 0.2 } : {});
          else o = M.merge(o, M.talk(t, seed));
        } else if (job === 'pipes') {
          o = M.merge(o, { aimL: [0.22, 2.3, 0.95], aimR: [-0.22 + Math.sin(t * 3.1) * 0.14, 2.3, 0.95], hold: PIPES, sway: Math.sin(t * 2.6) * 0.07, nod: 0.05 + Math.sin(t * 5.2) * 0.05,
                             bob: Math.abs(Math.sin(t * 2.6)) * 0.1 });
        } else if (job === 'weave') {
          o = M.merge(o, { aimL: [0.4 + Math.sin(t * 4 + seed) * 0.4, 1.0, 1.2], aimR: [-0.4 + Math.sin(t * 4 + seed + 2) * 0.4, 1.0, 1.2], nod: 0.35 });
        } else if (job === 'bind') {
          var pull = Math.max(0, Math.sin(t * 2.2 + seed));
          o = M.merge(o, { aimL: [0.5, 1.0 + pull * 0.5, 1.4 - pull * 0.5], aimR: [-0.5, 1.0 + pull * 0.5, 1.4 - pull * 0.5], lean: 0.34 - pull * 0.42, nod: 0.2 });
        } else if (job === 'mallet') {
          var hit = frac(t * 0.8 + seed), up = hit < 0.7 ? smooth(hit / 0.7) : 1 - smooth((hit - 0.7) / 0.12);
          o = M.merge(o, { ra: -1.0 - up * 1.5, la: -0.9, hold: MALLET, lean: 0.22 - up * 0.2, nod: 0.12 });
        } else if (job === 'stir') {
          o = M.merge(o, { aimR: [-0.3 + Math.cos(t * 2.4) * 0.35, 1.2, 1.3 + Math.sin(t * 2.4) * 0.3], la: -0.3, hold: SPOON, nod: 0.3, lean: 0.12 });
        } else if (job === 'spin') {
          o = M.merge(o, { aimL: [0.5, 2.2, 1.0], aimR: [-0.3, 1.7 + Math.sin(t * 1.4) * 0.25, 1.2], hold: SPINDLE, nod: 0.2 });
        } else if (job === 'sit') {
          o = M.merge(o, { sit: 'chair', seat: spec.seat || 1.4 }, frac(k / 9) < 0.4 ? M.sip(t, seed) : M.talk(t, seed), { hold: CUP });
        } else if (job === 'dance') {
          var w = t * 2.4 + seed;
          f = child(f, [0, 0, 0], 0, w, 0);
          o = M.merge(o, M.walk(t * 9, 0.4), { ra: -2.6 + Math.sin(t * 4.5) * 0.3, la: 0.5, lx: 0.7 });
        }
        o.t = t; o.hat = L.hat; o.hatColour = L.hatColour; o.band = L.band; o.kit = L.kit;
        if (job !== 'dance') o.turn = (o.turn || 0) * 0.3 + me.turn;
        person(pen, f, o, d < 70);
      };
      return me;
    });

    // two people over soup, who have seen flags before
    Rigs.register('totora_diner', function (spec) {
      var me = { radius: 10, at: spec.p, kind: 'totora_diner' }, seed = spec.seed || 0;
      me.draw = function (pen, t) {
        var M = global.Mannequin;
        if (!M || pen.away(spec.p) > 150) return;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        for (var s = -1; s <= 1; s += 2) {
          var g = child(f, [s * 2.7, 0, 0], 0, -s * Math.PI / 2, 0), L = looks(seed * 2 + s * 1.3);
          pen.part(g, 'box', [0, 0.6, -0.1], [1.4, 1.2, 1.4], '#8f5c34');
          var o = M.merge(M.idle(t, seed + s), { sit: 'chair', seat: 1.2 }, frac(t / 8 + (s > 0 ? 0.5 : 0)) < 0.45 ? M.sip(t, seed + s) : M.talk(t, seed + s * 2),
                          { hold: CUP, t: t, hat: L.hat, hatColour: L.hatColour, band: L.band, kit: L.kit.slice(1) });
          person(pen, g, o);
        }
      };
      return me;
    });

    // ------------------------------------------------- water from a spout
    Rigs.register('totora_spout', function (spec) {
      var reach = spec.reach || 2, fall = spec.fall || 3, w = spec.w || 0.6, me = { radius: 12, at: spec.p, kind: 'totora_spout' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), n = pen.near ? 7 : 4;
        for (var i = 0; i < n; i++) {
          var u = frac(i / n + t * 1.7), y = -fall * u * u, z = reach * u, s = w * (0.75 + 0.35 * Math.sin(i * 2.4 + t * 6));
          pen.part(f, 'box', [Math.sin(t * 5 + i) * 0.05 * w, y, z], [s, Math.max(0.3, fall * 0.34 * (0.4 + u)), s * 0.7], i % 2 ? '#dff8ff' : '#8fe4ff', { a: 0.72, rx: -0.5 * (1 - u) });
        }
        for (i = 0; i < 3; i++) {
          var q = frac(t * 1.1 + i / 3);
          pen.part(f, 'box', [0, -fall + 0.05, reach], [w * (1 + q * 3), 0.05, w * (0.8 + q * 2.2)], '#ffffff', { a: 0.5 * (1 - q), ry: i });
        }
      };
      return me;
    });

    // ------------------------------------------------------- a woven sail
    Rigs.register('totora_sail', function (spec) {
      var W = spec.w || 14, H = spec.hgt || 12, seed = spec.seed || 0, me = { radius: 24, at: spec.p, kind: 'totora_sail' };
      var BANDS = ['#ffd25c', '#ff2f8f', '#ffd25c', '#12c2bd', '#ffd25c', '#ff7d1c'];
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), rows = 6, cols = 3, i, j;
        var fill = 0.75 + Math.sin(t * 0.5 + seed) * 0.2 + Math.sin(t * 1.7 + seed) * 0.05;
        for (i = 0; i < rows; i++) {
          var v = (i + 0.5) / rows, w = W * (1 - v * 0.16);
          for (j = 0; j < cols; j++) {
            var u = (j + 0.5) / cols - 0.5;
            var z = fill * 2.8 * Math.sin(v * Math.PI) * (1 - u * u * 2.4) + Math.sin(t * 3 + i * 0.7 + j) * 0.1;
            var c = i === 0 || i === 5 ? (TEAM_LIGHT[spec.team] || BANDS[i]) : BANDS[i];
            pen.part(f, 'box', [u * w, -H * v, z], [w / cols + 0.12, H / rows + 0.24, 0.16], c, { rx: Math.cos(v * Math.PI) * -0.42 * fill, ry: u * -0.7 * fill, dec: 'totora_reedz', dw: 1 });
          }
        }
        // the sun on it, and the ropes to the deck
        pen.part(f, 'box', [0, -H * 0.5, fill * 2.8 + 0.2], [5.4, 5.4, 0.14], '#ffd21f', { dec: 'totora_sun' });
        for (var s = -1; s <= 1; s += 2) pen.rod(point(f, [s * W * 0.42, -H, 0.4]), point(f, [s * W * 0.36, -H - 9.4, -1.2]), 0.14, '#e9d6a0', null, 'box');
      };
      return me;
    });

    // ------------------------------------------------------ the yard's crane
    Rigs.register('totora_crane', function (spec) {
      var me = { radius: 30, at: spec.p, kind: 'totora_crane' }, seed = spec.seed || 0;
      me.draw = function (pen, t) {
        var cyc = frac(t / 26 + seed * 0.37), sl = smooth(clamp(cyc * 4, 0, 1)) - smooth(clamp(cyc * 4 - 2, 0, 1));
        var f = Rigs.frame(spec.p, (spec.yaw || 0) + (sl - 0.5) * 1.5, 1);
        var b = child(f, [0, 0, 0], -0.42, 0, 0);
        pen.part(b, 'box', [0, 0, 5.6], [0.8, 0.9, 13.4], '#8f5c34');
        pen.part(b, 'box', [0, 0, -2.4], [1.8, 1.8, 2.2], '#a8794e');
        pen.rod(point(f, [0, 1.6, 0]), point(b, [0, 0.4, 11.6]), 0.16, '#e9d6a0', null, 'box');
        var tip = point(b, [0, -0.4, 11.8]), len = 9 + Math.sin(cyc * TAU) * 2.4, sw = Math.sin(t * 1.3 + seed) * 0.07;
        var g = child(Rigs.frame(tip, (spec.yaw || 0), 1), [0, 0, 0], sw, 0, sw * 0.6), end = point(g, [0, -len, 0]);
        pen.rod(tip, end, 0.18, '#e9d6a0', null, 'box');
        var q = child(Rigs.frame(end, t * 0.2, 1), [0, 0, 0], 0, 0, sw);
        pen.part(q, 'box', [0, -1.0, 0], [6.4, 1.8, 1.8], '#ffbd2e', REED);
        pen.part(q, 'box', [0, -2.5, 0.2], [5.8, 1.4, 1.6], '#96c832', REED);
        for (var s = -1; s <= 1; s += 2) pen.part(q, 'box', [s * 1.7, -1.6, 0.1], [0.4, 3.4, 2.1], '#ff2f8f');
      };
      return me;
    });

    // ============================================ the sun over the temple
    /* A disc of gold on the roof of the shrine.  Left alone it turns with
       the hour.  When somebody runs with a flag it turns to look at them,
       and lights them up: whoever steals a flag here does it in the sun. */
    Rigs.register('totora_sundisc', function (spec, ctx) {
      var me = { radius: 60, at: spec.p, kind: 'totora_sundisc', yaw: Math.PI, pitch: 0, hot: 0, lock: false, beams: [] };
      me.update = function (dt, t) {
        var list = (ctx.flagSpots ? ctx.flagSpots() : []).filter(function (f) { return f.state === 'carried' && f.pos && f.pos[1] > -1; });
        list.sort(function (a, b) { return dist(a.pos, spec.p) - dist(b.pos, spec.p); });
        me.beams = list;
        if (list.length) {
          var q = list[0].pos, dx = q[0] - spec.p[0], dz = q[2] - spec.p[2];
          me.yaw = approachAngle(me.yaw, Math.atan2(dx, dz), 2.6, dt);
          me.pitch = approach(me.pitch, Math.atan2(spec.p[1] - q[1] - 3, Math.hypot(dx, dz)), 2.6, dt);
          if (!me.lock) { me.lock = true; if (ctx.sound) { var v = ctx.viewer && ctx.viewer(); ctx.sound('br_totora_sun', v ? v.eye : spec.p, 0.5); } }
        } else {
          me.lock = false;
          me.yaw = approachAngle(me.yaw, Math.PI + Math.sin(t * 0.07) * 0.9, 0.5, dt);
          me.pitch = approach(me.pitch, 0.1, 1, dt);
        }
        me.hot = approach(me.hot, list.length ? 1 : 0, 2, dt);
      };
      me.draw = function (pen, t) {
        var base = Rigs.frame(spec.p, 0, 1);
        pen.part(base, 'box', [0, -5.4, 0], [1.6, 4.4, 1.6], '#e8b23a', { m: 'metal' });
        var f = child(base, [0, 0, 0], 0, me.yaw, 0), g = child(f, [0, 0, 0], me.pitch, 0, 0), i;
        for (var s = -1; s <= 1; s += 2) pen.part(f, 'box', [s * 6.6, -2.2, 0], [0.9, 5.6, 0.9], '#c8902a', { m: 'metal' });
        pen.part(f, 'box', [0, -4.9, 0], [14.0, 0.9, 1.2], '#c8902a', { m: 'metal' });
        var spin = child(g, [0, 0, 0], 0, 0, t * 0.22);
        for (i = 0; i < 12; i++) {
          var a = child(spin, [0, 0, 0], 0, 0, i * TAU / 12), long = i % 2 ? 2.6 : 4.0;
          pen.part(a, 'box', [0, 4.6 + long / 2, 0], [i % 2 ? 1.1 : 1.6, long, 0.7], i % 2 ? '#ff9a2a' : '#ffd21f', me.hot > 0.3 ? { m: 'neon' } : { m: 'metal' });
        }
        pen.part(g, 'box', [0, 0, 0], [9.0, 9.0, 1.0], '#ffc62e', { rz: Math.PI / 4, m: 'metal' });
        pen.part(g, 'box', [0, 0, 0], [9.4, 9.4, 1.2], '#ffd24a', { m: 'metal' });
        pen.part(g, 'box', [0, 0, 0.64], [8.6, 8.6, 0.12], '#ffdf6a', { dec: 'totora_sun' });
        pen.part(child(g, [0, 0, 0], 0, Math.PI, 0), 'box', [0, 0, 0.64], [8.6, 8.6, 0.12], '#ffdf6a', { dec: 'totora_sun' });
        if (me.hot > 0.05) {
          var from = point(g, [0, 0, 1.2]);
          pen.part(g, 'box', [0, 0, 0.9], [4 + Math.sin(t * 6) * 0.3, 4 + Math.sin(t * 6) * 0.3, 0.3], '#fff6c0', { m: 'neon', a: 0.8 * me.hot, rz: t });
          me.beams.forEach(function (b, k) {
            var to = [b.pos[0], b.pos[1] + 2.6, b.pos[2]], q = Rigs.frame([b.pos[0], b.pos[1] + 0.1, b.pos[2]], t * 0.8, 1);
            pen.rod(from, to, 2.6, '#ffdf7a', { m: 'neon', a: 0.10 * me.hot }, 'box');
            pen.rod(from, to, 0.9, '#fff4c0', { m: 'neon', a: 0.20 * me.hot }, 'box');
            for (var i = 0; i < 8; i++) {
              var a = child(q, [0, 0, 0], 0, i * TAU / 8, 0);
              pen.part(a, 'box', [0, 0, 4.2 + Math.sin(t * 4 + k) * 0.3], [0.7, 0.06, 2.0], '#ffd21f', { m: 'neon', a: 0.55 * me.hot });
            }
          });
        }
      };
      return me;
    });

    // ------------------------------------------------- a fire in a bowl
    Rigs.register('totora_fire', function (spec) {
      var seed = spec.seed || 0, c = spec.c || '#ffb52e', S = spec.s || 1, cold = c.toLowerCase() === '#6ff2e4';
      var A = cold ? ['#2fd8c8', '#6ff2e4', '#d8fff8'] : ['#ff6a1a', '#ffb52e', '#fff0a0'];
      var me = { radius: 8, at: spec.p, kind: 'totora_fire' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 260) return;
        var f = Rigs.frame(spec.p, seed, S), n = pen.near ? 9 : 5;
        for (var i = 0; i < n; i++) {
          var u = frac(t * (0.9 + (i % 3) * 0.16) + hash(i + seed)), s = (1.15 - u) * (0.9 - (i % 3) * 0.16);
          pen.part(f, 'box', [Math.sin(t * 3 + i * 2.3) * 0.34 * u + (hash(i * 3.3 + seed) - 0.5) * 0.9, u * 2.9, (hash(i * 5.1 + seed) - 0.5) * 0.9],
                   [s, s * 1.3, s], A[u < 0.3 ? 2 : u < 0.62 ? 1 : 0], { m: 'neon', a: 0.95 - u * 0.5, ry: t * 2 + i, rz: 0.6 });
        }
      };
      return me;
    });

    // -------------------------- water coming down the steps of the pyramid
    Rigs.register('totora_cascade', function (spec) {
      var st = spec.steps || [], W = spec.w || 3, water = spec.water || 0, mid = st[Math.floor(st.length / 2)] || [spec.p[2], 0];
      var me = { radius: 40, at: [spec.p[0], mid[1], mid[0]], kind: 'totora_cascade' };
      me.draw = function (pen, t) {
        if (pen.away(me.at) > 330) return;
        var near = pen.near, x = spec.p[0], back = spec.src, i, j;
        for (i = 0; i < st.length; i++) {
          var z = st[i][0], y = st[i][1], y2 = i + 1 < st.length ? st[i + 1][1] : water;
          // along the tread, then over the edge
          pen.part(Rigs.frame([x, y + 0.1, (z + back) / 2], 0, 1), 'box', [0, 0, 0], [W, 0.16, back - z], '#7fdcff', { a: 0.55 });
          pen.part(Rigs.frame([x, (y + y2) / 2 + 0.1, z - 0.3], 0, 1), 'box', [0, 0, 0], [W, y - y2 + 0.2, 0.5], '#9fe8ff', { a: 0.6 });
          for (j = 0; j < (near ? 5 : 2); j++) {
            var u = frac(t * 0.9 + j * 0.2 + i * 0.37), q = (hash(j * 3.1 + i) - 0.5) * (W - 0.8), L = back - z + (y - y2), d = u * L;
            var p = d < back - z ? [x + q, y + 0.22, back - d] : [x + q, y - (d - (back - z)) + 0.1, z - 0.62];
            pen.part(Rigs.frame(p, 0, 1), 'box', [0, 0, 0], d < back - z ? [0.5, 0.1, 1.3] : [0.5, 0.9, 0.12], '#ffffff', { a: 0.85 });
          }
          for (j = 0; near && j < 3; j++) {
            var v = frac(t * 1.6 + j / 3 + i * 0.21);
            pen.part(Rigs.frame([x + (hash(j + i * 7) - 0.5) * W, y2 + 0.2 + v * 0.7, z - 0.7 - v * 0.8], t + j, 1), 'box', [0, 0, 0], [0.7 * (1 - v), 0.5 * (1 - v), 0.7 * (1 - v)], '#ffffff', { a: 0.7 });
          }
          back = z - 0.3;
        }
      };
      return me;
    });

    // ------------------------------------------------------ the moon pool
    Rigs.register('totora_moonglow', function (spec) {
      var me = { radius: 30, at: spec.p, kind: 'totora_moonglow' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 260) return;
        var f = Rigs.frame(spec.p, 0, 1), i, k;
        for (i = 0; i < 3; i++) {
          var u = frac(t * 0.11 + i / 3), r = 3 + u * 13, o = { a: 0.5 * (1 - u), m: 'neon' };
          for (k = 0; k < 4; k++) pen.part(child(f, [0, 0.03, 0], 0, k * Math.PI / 2 + 0.2, 0), 'box', [0, 0, r], [r * 2, 0.05, 0.35], '#e4f4ff', o);
        }
        for (i = 0; i < 10; i++) {
          var a = t * (0.1 + (i % 3) * 0.04) + i * 0.63, d = 6 + (i % 4) * 3, y = 1.2 + (Math.sin(t * 0.6 + i * 1.9) + 1) * 2.2;
          pen.part(Rigs.frame([spec.p[0] + Math.cos(a) * d, spec.p[1] + y, spec.p[2] + Math.sin(a) * d], t + i, 1), 'box', [0, 0, 0], [0.34, 0.34, 0.34], '#dff2ff', { m: 'neon', a: 0.8, rz: 0.7 });
        }
      };
      return me;
    });

    // ================================================== under the lake
    /* A frog, out of boxes, as it swims: the hind legs draw up and drive
       back, the front ones trail.  ``k`` 0..1 the stroke, ``o``: skin,
       spots, throat (0..1 blown out), blink, look (the eyes, -1..1). */
    var swimFrog = function (pen, f, o) {
      var c = o.c || '#4fae5a', d = o.d || '#2f7f48', w = o.belly || '#e8f0b0', near = pen.near !== false, s, i;
      var draw = o.kick || 0, tucked = 1 - draw;                  // draw 1: legs out straight behind
      pen.part(f, 'box', [0, 0, 0], [3.4, 1.7, 4.0], c);
      pen.part(f, 'box', [0, 0.35, -0.6], [2.9, 1.5, 3.4], c);
      pen.part(f, 'box', [0, -0.62, 0.2], [2.9, 0.9, 3.7], w);
      pen.part(f, 'box', [0, 0.25, 2.3], [3.2, 1.5, 1.5], c);
      pen.part(f, 'box', [0, -0.45, 2.5], [3.0, 0.5, 1.4], w);
      if (o.throat > 0.02) pen.part(f, 'box', [0, -0.9 - o.throat * 0.4, 1.9], [2.2 + o.throat, 0.9 + o.throat, 1.6 + o.throat * 0.6], '#fff6c8');
      pen.part(f, 'box', [0, -0.12, 3.06], [2.7, 0.12, 0.1], d);
      for (i = 0; near && i < 7; i++) pen.part(f, 'box', [(hash(i * 3.3) - 0.5) * 2.5, 1.12, -1.7 + i * 0.5], [0.55 + hash(i) * 0.5, 0.12, 0.6], d);
      for (s = -1; s <= 1; s += 2) {
        pen.part(f, 'box', [s * 1.05, 1.25, 1.9], [1.1, 1.0, 1.1], c);
        pen.part(f, 'box', [s * 1.1, 1.35, 2.48], [0.86, 0.8 * (o.blink ? 0.12 : 1), 0.14], '#ffd21f', { m: 'neon' });
        if (!o.blink) pen.part(f, 'box', [s * 1.1 + (o.look || 0) * 0.18, 1.33, 2.58], [0.3, 0.62, 0.1], '#0d1a10');
        // a front leg
        var a = child(f, [s * 1.6, -0.3, 1.3], 0.5 - draw * 0.9, 0, s * (0.9 - draw * 0.4));
        pen.part(a, 'box', [0, -0.8, 0], [0.6, 1.7, 0.6], c);
        pen.part(a, 'box', [0, -1.7, 0.3], [1.0, 0.24, 1.1], d);
        // and a hind one: thigh, shin, a foot like a paddle
        var h = child(f, [s * 1.5, 0, -1.5], 0, s * lerp(-1.9, -0.25, draw), 0);
        pen.part(h, 'box', [0, 0, -1.3], [1.1, 0.95, 2.7], c);
        var q = child(h, [0, 0, -2.5], 0, s * lerp(2.5, 0.18, draw), 0);
        pen.part(q, 'box', [0, 0, -1.2], [0.75, 0.7, 2.6], c);
        var g = child(q, [0, 0, -2.4], 0, s * lerp(-1.7, 0.1, draw), 0);
        pen.part(g, 'box', [0, 0, -0.9], [1.7, 0.22, 2.0], d);
        for (i = -1; near && i <= 1; i++) pen.part(g, 'box', [i * 0.7, 0, -2.1], [0.34, 0.2, 0.7], d);
      }
    };

    /* The crystal pool: a frog as big as a car who has all the time in the
       world, two of a more usual enormity, a shoal, and the weed.  She keeps
       to the glass when there is somebody to look at -- best of all somebody
       with a flag. */
    Rigs.register('totora_frogpool', function (spec, ctx) {
      var A = spec.area, y0 = spec.y0, y1 = spec.y1, seed = spec.seed || 0;
      var cx = (A[0] + A[1]) / 2, cz = (A[2] + A[3]) / 2, me = { radius: 45, at: [cx, -10, cz], kind: 'totora_frogpool', stare: 0, croak: 0 };
      var big = [cx, -11, cz], yaw = 0, phase = 0, who = null, blinkAt = 0;
      var small = [{ s: 0.62, c: '#ff9a3a', d: '#c8621a', ph: 1.3 }, { s: 0.5, c: '#5ac8e8', d: '#2a88b8', ph: 4.1 }];
      me.update = function (dt, t) {
        who = carrierNear(ctx, me.at, 90) || nearest(ctx, me.at, 46);
        var q = who && who.pos, target, sp;
        if (q) {
          // level with them, nose to the glass (or straight up under the panes)
          target = q[1] > -3 ? [clamp(q[0], A[0] + 5, A[1] - 5), y1 - 5.4, clamp(q[2], A[2] + 6, A[3] - 6)] :
            [clamp(q[0], A[0] + 5, A[1] - 5), clamp(q[1] + 4, y0 + 3.4, y1 - 4.4), A[3] - 5.6];
          sp = 5.5;
        } else {
          target = [cx + Math.sin(t * 0.13 + seed) * (A[1] - A[0]) * 0.32, (y0 + y1) / 2 + Math.sin(t * 0.21) * 1.4, cz + Math.sin(t * 0.26 + seed) * (A[3] - A[2]) * 0.22];
          sp = 3.2;
        }
        var d = dist(target, big), step = Math.min(d, sp * dt);
        if (d > 0.4) {
          for (var i = 0; i < 3; i++) big[i] += (target[i] - big[i]) / d * step;
          phase += dt * (0.5 + step / Math.max(dt, 1e-3) * 0.09);
        }
        var face = q && d < 6 ? Math.atan2(q[0] - big[0], q[2] - big[2]) : Math.atan2(target[0] - big[0], target[2] - big[2]);
        yaw = approachAngle(yaw, face, 1.6, dt);
        me.moving = approach(me.moving || 0, d > 1.2 ? 1 : 0, 3, dt);
        me.stare = approach(me.stare, q && d < 6 ? 1 : 0, 2, dt);
        me.croak = approach(me.croak, 0, 1.4, dt);
        if (me.stare > 0.7 && t - (me.said || -100) > 7) { if (say(me, ctx, 'croak', t, 7, 60, 0.9)) me.croak = 1; }
        if (t > blinkAt) blinkAt = t + 2.6 + hash(Math.floor(t)) * 3;
      };
      me.draw = function (pen, t) {
        // seen through the window, or down through the panes: from nowhere else
        var eye = pen.eye, off = eye ? Math.hypot(eye[0] - cx, eye[2] - cz) : 0;
        if (eye && (eye[1] > -2 ? off > 62 : off > 120)) return;
        var near = pen.near, i;
        pen.near = true;
        var look = 0;
        if (who && who.pos) look = clamp(Math.sin(Math.atan2(who.pos[0] - big[0], who.pos[2] - big[2]) - yaw) * 2, -1, 1);
        var f = child(Rigs.frame([big[0], big[1] + Math.sin(t * 1.1) * 0.25, big[2]], yaw, 1.9), [0, 0, 0], who && who.pos[1] > -3 ? -0.7 * me.stare : 0, 0, Math.sin(t * 0.7) * 0.05);
        var st = Math.max(0, Math.sin(phase * TAU));
        swimFrog(pen, f, { c: '#4fae5a', d: '#2c7c46', kick: me.moving * st, throat: me.croak, look: look, blink: blinkAt - t < 0.14 });
        for (i = 0; i < small.length; i++) {
          var q = small[i], a = t * (0.24 + i * 0.07) * (i ? -1 : 1) + q.ph, rx = (A[1] - A[0]) * 0.36, rz = (A[3] - A[2]) * 0.3;
          var p = [cx + Math.cos(a) * rx, (y0 + y1) / 2 + 2.6 - i * 3 + Math.sin(t * 0.5 + q.ph) * 1.2, cz - 3 + Math.sin(a) * rz];
          var v = Math.atan2(-Math.sin(a) * rx * (i ? -1 : 1), Math.cos(a) * rz * (i ? -1 : 1));
          swimFrog(pen, Rigs.frame(p, v, q.s * 1.5), { c: q.c, d: q.d, kick: Math.max(0, Math.sin(t * 2.2 + q.ph)), look: 0, blink: frac(t * 0.3 + i) > 0.96 });
        }
        // a shoal that turns all at once
        for (i = 0; i < 16; i++) {
          var u = t * 0.42 + i * 0.05, w = Math.sin(u * 0.7) * 0.5, r = 13 + Math.sin(u * 1.3) * 2;
          var x = cx + Math.cos(u) * r + (hash(i) - 0.5) * 5, z = cz + Math.sin(u) * 9 + (hash(i * 3.1) - 0.5) * 4, y = -9 + Math.sin(u * 0.9) * 2 + (hash(i * 7.7) - 0.5) * 3;
          var g = Rigs.frame([x, y, z], Math.atan2(-Math.sin(u) * r, Math.cos(u) * 9), 1);
          pen.part(g, 'box', [0, 0, 0], [0.24, 0.6, 1.3], i % 4 ? '#ffd86a' : '#ff8a4a');
          pen.part(g, 'box', [Math.sin(t * 11 + i) * 0.12, 0, -0.85], [0.12, 0.7, 0.5], '#fff2c0', { ry: Math.sin(t * 11 + i) * 0.5 });
          if (w > 2) break;
        }
        // weed on the floor, leaning with the water; bubbles off it
        for (i = 0; i < 18; i++) {
          var bx = lerp(A[0] + 1, A[1] - 1, hash(i * 2.3 + 0.7)), bz = lerp(A[2] + 1, A[3] - 9, hash(i * 5.9 + 0.2)), hgt = 3 + hash(i * 4.1) * 5;
          var b = Rigs.frame([bx, y0, bz], hash(i) * 3, 1);
          for (var j = 0; j < 4; j++) {
            b = child(b, [0, j ? hgt / 4 : 0, 0], Math.sin(t * 0.8 + i + j * 0.6) * 0.13, 0, Math.cos(t * 0.6 + i * 1.7 + j * 0.5) * 0.12);
            pen.part(b, 'box', [0, hgt / 8, 0], [0.8 - j * 0.14, hgt / 4 + 0.1, 0.16], ['#2f9a5a', '#58c04a', '#1f8a7a'][i % 3]);
          }
        }
        for (i = 0; i < 14; i++) {
          var v2 = frac(t * (0.12 + hash(i) * 0.08) + hash(i * 6.1)), sx = i < 6 ? big[0] + (hash(i * 2.2) - 0.5) * 3 : lerp(A[0] + 2, A[1] - 2, hash(i * 9.3)), sz = i < 6 ? big[2] + 2 : lerp(A[2] + 2, A[3] - 3, hash(i * 1.7));
          var sy = i < 6 ? big[1] : y0, z2 = 0.2 + hash(i * 3) * 0.3;
          pen.part(Rigs.frame([sx + Math.sin(t * 3 + i) * 0.3, lerp(sy, y1, v2), sz], 0, 1), 'box', [0, 0, 0], [z2, z2, z2], '#e8ffff', { a: 0.7, rx: 0.6, rz: 0.6 });
        }
        pen.near = near;
      };
      return me;
    });

    // --------------------------- daylight, down through a pane in the lake
    Rigs.register('totora_shaft', function (spec) {
      var W = spec.w || 7, D = spec.d || 7, top = spec.top || 0, H = top - spec.p[1], seed = spec.seed || 0;
      var me = { radius: 16, at: [spec.p[0], spec.p[1] + H / 2, spec.p[2]], kind: 'totora_shaft' };
      me.draw = function (pen, t) {
        if (pen.eye && pen.eye[1] > 3) return;
        if (pen.away(me.at) > 170) return;
        var f = Rigs.frame(spec.p, 0, 1), i;
        for (i = 0; i < 4; i++) {
          var u = Math.sin(t * 0.33 + i * 1.7 + seed), w = W * (0.22 + 0.1 * Math.sin(t * 0.5 + i));
          pen.part(f, 'box', [(i - 1.5) * W * 0.24 + u * 0.5, H / 2, (i % 2 - 0.5) * D * 0.3], [w, H, D * 0.42], '#c8fff6', { a: 0.075 + 0.03 * Math.sin(t * 0.8 + i), m: 'neon', rz: u * 0.03 });
        }
        // what the ripples do to it on the floor
        for (i = 0; i < 9; i++) {
          var x = (hash(i * 3.3 + seed) - 0.5) * W * 0.86 + Math.sin(t * 0.9 + i * 2.1) * 0.6, z = (hash(i * 7.1 + seed) - 0.5) * D * 0.86 + Math.cos(t * 0.7 + i) * 0.6;
          pen.part(f, 'box', [x, 0.12, z], [1.1 + Math.sin(t * 1.9 + i * 3) * 0.7, 0.03, 0.24], '#f0fff8', { a: 0.5, m: 'neon', ry: i * 1.1 + Math.sin(t * 0.4 + i) * 0.4 });
        }
        for (i = 0; i < 7; i++) {
          var v = frac(t * 0.05 + hash(i * 5.5 + seed));
          pen.part(f, 'box', [(hash(i * 2.9 + seed) - 0.5) * W * 0.7 + Math.sin(t * 0.6 + i) * 0.4, H * (1 - v), (hash(i * 8.3) - 0.5) * D * 0.7], [0.14, 0.14, 0.14], '#ffffff', { a: 0.8, m: 'neon', rx: t, ry: i });
        }
      };
      return me;
    });

    // ------------------------------- the sun's boat, never quite still
    Rigs.register('totora_sunboat', function (spec, ctx) {
      var me = { radius: 30, at: spec.p, kind: 'totora_sunboat', hot: 0 };
      me.update = function (dt) {
        var out = (ctx.flagSpots ? ctx.flagSpots() : []).some(function (f) { return f.state === 'carried'; });
        me.hot = approach(me.hot, out ? 1 : 0, 1.5, dt);
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var f = Rigs.frame(spec.p, 0, 1), i;
        for (i = 0; i < 18; i++) {
          var u = frac(t * 0.16 + hash(i * 3.7)), x = (hash(i * 5.3) - 0.5) * 22, z = (hash(i * 9.1) - 0.5) * 6;
          pen.part(f, 'box', [x + Math.sin(t + i) * 0.4, u * 7.6, z], [0.26, 0.26, 0.26], i % 3 ? '#ffe27a' : '#ffffff', { m: 'neon', a: Math.sin(u * Math.PI) * 0.95, rx: t * 2, rz: i });
        }
        for (i = 0; i < 8; i++) {
          var a = child(f, [0, 4.6, 0], 0, 0, i * TAU / 8 + t * 0.3);
          pen.part(a, 'box', [0, 4.2 + Math.sin(t * 2 + i) * 0.2, 0], [0.5, 1.6 + me.hot * 0.8, 0.5], '#ffd21f', { m: 'neon', a: 0.5 + me.hot * 0.4 });
        }
      };
      return me;
    });

    // ========================================== the village, going about it
    Rigs.register('totora_smoke', function (spec) {
      var seed = spec.seed || 0, S = spec.big ? 1.8 : spec.small ? 0.6 : 1, H = spec.big ? 34 : spec.small ? 7 : 16;
      var me = { radius: H, at: spec.p, kind: 'totora_smoke' };
      me.draw = function (pen, t) {
        var far = pen.away(spec.p);
        if (far > (spec.big ? 700 : 300)) return;
        var n = pen.near ? 9 : 6, f = Rigs.frame(spec.p, seed, 1);
        for (var i = 0; i < n; i++) {
          var u = frac(t * 0.11 + i / n + seed * 0.13), s = S * (0.8 + u * 2.6);
          pen.part(f, 'box', [Math.sin(t * 0.5 + i * 1.3 + seed) * u * 1.6 * S + u * H * 0.28, u * H, Math.cos(t * 0.4 + i) * u * 1.2 * S], [s, s * 0.8, s],
                   i % 2 ? '#f4f0ea' : '#e2dcd6', { a: 0.52 * (1 - u) * Math.min(1, u * 8), ry: u * 2 + i, rx: u + i * 0.4 });
        }
      };
      return me;
    });

    /* Little flags on a string, from ``p`` to ``q``. */
    var stringed = function (a, b, sag, u) {
      return [lerp(a[0], b[0], u), lerp(a[1], b[1], u) - Math.sin(u * Math.PI) * sag, lerp(a[2], b[2], u)];
    };
    Rigs.register('totora_bunting', function (spec) {
      var a = spec.p, b = spec.q, seed = spec.seed || 0, L = dist(a, b), sag = Math.min(2.6, L * 0.07), n = Math.max(5, Math.round(L / 2.1));
      var mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + Math.PI / 2;
      var me = { radius: L / 2 + 4, at: mid, kind: 'totora_bunting' };
      me.draw = function (pen, t) {
        var d = pen.away(mid), far = d > 110;
        if (d > 230) return;
        var segs = far ? 3 : Math.max(4, Math.round(n / 3)), i, p = a;
        for (i = 1; i <= segs; i++) { var q = stringed(a, b, sag, i / segs); pen.rod(p, q, 0.09, '#fff6e2', null, 'box'); p = q; }
        for (i = 0; i < n; i += far ? 2 : 1) {
          var at = stringed(a, b, sag, (i + 0.5) / n), w = Math.sin(t * 3.4 + i * 0.9 + seed) * 0.4;
          var f = child(Rigs.frame(at, yaw, 1), [0, 0, 0], w, 0, 0);
          pen.part(f, 'box', [0, -0.7, 0], [far ? 1.8 : 1.2, 1.3, 0.07], CLOTH[(i + Math.abs(Math.round(seed * 2))) % 7]);
          if (d < 60) pen.part(f, 'box', [0, -1.3, 0.02], [0.6, 0.4, 0.07], CLOTH[(i + 3) % 7]);
        }
      };
      return me;
    });

    /* The cloths over the canyon street, filling and falling. */
    Rigs.register('totora_sails', function (spec) {
      var W = spec.w || 18, list = spec.strips || [], z0 = list.length ? list[Math.floor(list.length / 2)][0] : spec.p[2];
      var me = { radius: 40, at: [spec.p[0], spec.p[1], z0], kind: 'totora_sails' };
      me.draw = function (pen, t) {
        if (pen.away(me.at) > 260) return;
        list.forEach(function (st, k) {
          var c = CLOTH[(st[1] * 2 + 1) % 7], n = 7;
          for (var i = 0; i < n; i++) {
            var u = (i + 0.5) / n, x = (u - 0.5) * W, bow = Math.sin(u * Math.PI), lift = Math.sin(t * 1.1 + k * 1.4) * 0.6 + Math.sin(t * 2.3 + i * 0.8 + k) * 0.18;
            var slope = Math.cos(u * Math.PI) * (1.5 - lift * 0.5) * Math.PI / W;
            pen.part(Rigs.frame([spec.p[0] + x, spec.p[1] - bow * (1.5 - lift * 0.5), st[0]], 0, 1), 'box', [0, 0, 0], [W / n + 0.12, 0.09, 4.6], i % 2 ? c : '#fff6e2',
                     { rz: -slope, rx: Math.sin(t * 1.7 + i + k) * 0.05, dec: AGUAYO[k % 3].dec, dw: 1 });
          }
        });
      };
      return me;
    });

    Rigs.register('totora_laundry', function (spec) {
      var W = spec.w || 10, seed = spec.seed || 0, me = { radius: W, at: spec.p, kind: 'totora_laundry' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 200) return;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), n = Math.max(3, Math.round(W / 2.6));
        pen.part(f, 'box', [0, 0, 0], [W, 0.08, 0.08], '#fff6e2');
        for (var i = 0; i < n; i++) {
          var x = (i + 0.5) / n * W - W / 2, h = 2.4 + hash(i + seed) * 1.8, w = Math.sin(t * 2.2 + i * 1.1 + seed) * 0.28 + 0.12;
          var g = child(f, [x, 0, 0], w, 0, 0);
          pen.part(g, 'box', [0, -h * 0.25, 0], [2.1, h * 0.5, 0.08], CLOTH[(i * 2 + 1) % 7], AGUAYO[i % 3]);
          pen.part(child(g, [0, -h * 0.5, 0], w * 0.9, 0, 0), 'box', [0, -h * 0.25, 0], [2.1, h * 0.5, 0.08], CLOTH[(i * 2 + 1) % 7], AGUAYO[i % 3]);
        }
      };
      return me;
    });

    // a long ribbon off the top of a pole, in the team's colours
    Rigs.register('totora_streamer', function (spec) {
      var seed = spec.seed || 0, c = TEAM[spec.team] || CLOTH[0], me = { radius: 12, at: spec.p, kind: 'totora_streamer' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 380) return;
        for (var s = 0; s < 2; s++) {
          var f = Rigs.frame(spec.p, 0.7 + Math.sin(t * 0.23 + seed) * 0.5 + s * 0.3, 1);
          for (var i = 0; i < 7; i++) {
            f = child(f, [0, 0, i ? 1.3 : 0.2], 0.1 + Math.sin(t * 2.6 - i * 0.8 + seed + s * 2) * 0.24, Math.sin(t * 2.1 - i * 0.7 + s) * 0.2, 0);
            pen.part(f, 'box', [0, -s * 0.6, 0.65], [0.08, 0.95 - i * 0.08, 1.4], (i + s) % 3 === 2 ? '#ffd21f' : s ? '#fff6e2' : c);
          }
        }
      };
      return me;
    });

    Rigs.register('totora_flagpole', function (spec) {
      var seed = spec.seed || 0, c = TEAM[spec.team] || CLOTH[0], me = { radius: 8, at: spec.p, kind: 'totora_flagpole' };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 420) return;
        var f = Rigs.frame([spec.p[0], spec.p[1] - 1.9, spec.p[2]], 0.9 + Math.sin(t * 0.2 + seed) * 0.4, 1);
        pen.part(Rigs.frame(spec.p, 0, 1), 'box', [0, 0.3, 0], [0.9, 0.7, 0.9], '#ffd21f');
        for (var i = 0; i < 5; i++) {
          f = child(f, [0, 0, i ? 1.3 : 0.6], 0, Math.sin(t * 3 - i * 0.9 + seed) * 0.24, 0);
          for (var j = 0; j < 3; j++) pen.part(f, 'box', [0, 1.05 - j * 1.05, 0.65], [0.09, 1.05, 1.34], j === 1 ? '#fff6e2' : c);
          if (i === 2) pen.part(f, 'box', [0.06, 0, 0.65], [0.1, 1.4, 1.0], '#ffd21f');
        }
      };
      return me;
    });

    /* Radio Totora: a light on the mast, rings going out from it, and tunes
       falling out of the loudspeaker. */
    Rigs.register('totora_radio', function (spec, ctx) {
      var sp = spec.speaker_p || spec.p, seed = spec.seed || 0, me = { radius: 60, at: spec.p, kind: 'totora_radio' };
      var ear = { at: sp };
      me.update = function (dt, t) { say(ear, ctx, 'radio', t, 11, 42, 0.8); };
      me.draw = function (pen, t) {
        var f = Rigs.frame(spec.p, t * 0.4, 1), on = frac(t * 0.7) < 0.5, i;
        pen.part(f, 'box', [0, 0.6, 0], [1.3, 1.2, 1.3], on ? '#ff4a3a' : '#7a1a18', on ? { m: 'neon' } : null);
        for (i = 0; i < 3; i++) {
          var u = frac(t * 0.45 + i / 3), r = 1.5 + u * 9, k;
          for (k = 0; k < 8; k++) pen.part(child(f, [0, 0.6, 0], 0, k * TAU / 8, 0), 'box', [0, 0, r], [r * 0.7, 0.14, 0.14], '#ffd6d0', { m: 'neon', a: 0.55 * (1 - u) });
        }
        if (pen.away(sp) > 130) return;
        for (i = 0; i < 5; i++) {
          var v = frac(t * 0.24 + i / 5 + seed * 0.1), g = Rigs.frame([sp[0] - Math.sign(spec.p[0]) * v * 5, sp[1] + v * 4 + Math.sin(t * 2 + i) * 0.4, sp[2] + Math.sin(i * 2.4 + v * 3) * 2], 0.8, 1 - v * 0.3);
          pen.part(g, 'box', [0, 0, 0], [0.7, 0.55, 0.2], CLOTH[i % 7], { a: 1 - v * v });
          pen.part(g, 'box', [0.3, 0.8, 0], [0.13, 1.6, 0.16], CLOTH[i % 7], { a: 1 - v * v });
          pen.part(g, 'box', [0.55, 1.45, 0], [0.55, 0.3, 0.16], CLOTH[i % 7], { a: 1 - v * v, rz: -0.4 });
        }
      };
      return me;
    });

    /* The guinea pigs: out of the palace for a nibble, stock still at a
       footstep, and home again if it is a near one. */
    Rigs.register('totora_cuyes', function (spec, ctx) {
      var N = 6, seed = spec.seed || 0, me = { radius: 12, at: spec.p, kind: 'totora_cuyes', blocks: true, fright: -100 }, pigs = [], i;
      var COATS = [['#c8803a', '#fff6e2'], ['#fff6e2', '#3a2c28'], ['#5a3a28', '#c8803a'], ['#3a3034', '#fff6e2'], ['#e8b46a', '#fff6e2'], ['#fff6e2', '#e8a05a']];
      for (i = 0; i < N; i++) pigs.push({ x: 0, z: 0, yaw: hash(i) * 6, step: 0, door: i % 4, run: 0 });
      me.update = function (dt, t) {
        var p = nearest(ctx, spec.p, 22), d = p ? dist(p.pos, spec.p) : 99;
        if (d < 11 && t - me.fright > 3) { me.fright = t; say(me, ctx, 'cuy', t, 3, 40, 0.8); }
        for (var i = 0; i < N; i++) {
          var g = pigs[i], slot = Math.floor(t / 5 + i * 0.37), home = t - me.fright < 4;
          var a = g.door * Math.PI / 2, r = 4.6 + hash(slot * 1.7 + i) * 3.4, da = (hash(slot * 3.1 + i * 2) - 0.5) * 1.3;
          var tx = home ? Math.sin(a) * 3.2 : Math.sin(a + da) * r, tz = home ? Math.cos(a) * 3.2 : Math.cos(a + da) * r;
          var still = d < 20 && !home, dx = tx - g.x, dz = tz - g.z, l = Math.hypot(dx, dz), v = still ? 0 : Math.min(l, (home ? 9 : 2.4) * dt);
          if (l > 0.12 && v > 0) { g.x += dx / l * v; g.z += dz / l * v; g.yaw = approachAngle(g.yaw, Math.atan2(dx, dz), 10, dt); g.step += v * 3; g.run = 1; } else g.run = 0;
        }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 110) return;
        for (var i = 0; i < N; i++) {
          var g = pigs[i], c = COATS[i % 6], hop = g.run ? Math.abs(Math.sin(g.step * 2)) * 0.18 : 0, chew = g.run ? 0 : Math.sin(t * 9 + i) * 0.05;
          var f = Rigs.frame([spec.p[0] + g.x, spec.p[1] + 0.06 + hop, spec.p[2] + g.z], g.yaw, 1.15);
          pen.part(f, 'box', [0, 0.52, -0.2], [0.86, 0.8, 1.25], c[0]); pen.part(f, 'box', [0, 0.55, -0.45], [0.9, 0.84, 0.5], c[1]);
          pen.part(f, 'box', [0, 0.6 + chew, 0.62], [0.72, 0.66, 0.6], c[1]); pen.part(f, 'box', [0, 0.46 + chew, 0.96], [0.4, 0.34, 0.16], '#ffb3c0');
          for (var s = -1; s <= 1; s += 2) {
            pen.part(f, 'box', [s * 0.34, 0.98, 0.5], [0.26, 0.24, 0.1], '#ffb3c0'); pen.part(f, 'box', [s * 0.37, 0.7, 0.78], [0.08, 0.16, 0.16], '#141014');
            pen.part(f, 'box', [s * 0.3, 0.1, 0.3], [0.2, 0.2, 0.3], '#ffb3c0'); pen.part(f, 'box', [s * 0.3, 0.1, -0.55], [0.22, 0.2, 0.36], '#ffb3c0');
          }
        }
      };
      return me;
    });

    /* The selfie booth: a camera on three legs, and the most photographed
       llama in the hemisphere.  Stand by her and it goes off. */
    Rigs.register('totora_selfie', function (spec, ctx) {
      var spot = spec.spot_p || spec.p, me = { radius: 16, at: spec.p, kind: 'totora_selfie', stood: 0, shot: -100 };
      me.update = function (dt, t) {
        var p = nearest(ctx, spot, 6.5);
        me.stood = p ? me.stood + dt : 0;
        if (me.stood > 1.1 && t - me.shot > 7) { me.shot = t; if (ctx.sound) ctx.sound('br_totora_shutter', spec.p, 1); }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), top = point(f, [0, 4.4, 0]), age = t - me.shot;
        for (var i = 0; i < 3; i++) pen.rod(top, point(f, [Math.sin(i * TAU / 3) * 1.7, 0, Math.cos(i * TAU / 3) * 1.7]), 0.22, '#5d3a20', null, 'box');
        pen.part(f, 'box', [0, 5.1, 0], [2.0, 1.5, 1.2], '#d8203a'); pen.part(f, 'box', [0, 5.1, 0.8], [0.95, 0.95, 0.7], '#1b1d20'); pen.part(f, 'box', [0, 5.1, 1.18], [0.6, 0.6, 0.1], '#8fe4ff', { m: 'neon' });
        pen.part(f, 'box', [0.6, 6.1, 0], [0.7, 0.5, 0.6], age < 0.16 ? '#ffffff' : '#ffe9a8', { m: 'neon' });
        if (age < 0.2) {
          var k = 1 - age / 0.2;
          pen.part(f, 'box', [0.6, 6.0, 1.4], [6 * k, 6 * k, 0.3], '#ffffff', { m: 'neon', a: 0.8 * k, rz: 0.78 });
          pen.part(Rigs.frame([spot[0], spot[1] + 4, spot[2]], 0, 1), 'box', [0, 0, 0], [11, 9, 9], '#ffffff', { m: 'neon', a: 0.28 * k });
        }
        // the print: comes out of the front, and there is always a frog in it
        if (age > 0.5 && age < 6) {
          var u = smooth((age - 0.5) / 1.2), g = child(f, [0, 4.3 + Math.max(0, age - 2.4) * 0.9, 0.8 + u * 0.5], -0.25, Math.sin(age * 2) * 0.2, 0);
          var o = { a: age > 5 ? 6 - age : 1 };
          pen.part(g, 'box', [0, -0.9 * u, 0], [1.7, 1.9 * u + 0.05, 0.08], '#ffffff', o);
          if (u > 0.9) {
            pen.part(g, 'box', [0, -0.75, 0.06], [1.4, 1.2, 0.04], '#8fd8ff', o); pen.part(g, 'box', [-0.3, -0.85, 0.09], [0.34, 0.8, 0.04], '#fff6e4', o);
            pen.part(g, 'box', [-0.3, -0.52, 0.12], [0.44, 0.12, 0.04], '#1a1a2e', o); pen.part(g, 'box', [0.36, -1.02, 0.09], [0.6, 0.4, 0.04], '#4fae5a', o);
            pen.part(g, 'box', [0.24, -0.78, 0.12], [0.16, 0.14, 0.04], '#ffd21f', o); pen.part(g, 'box', [0.5, -0.78, 0.12], [0.16, 0.14, 0.04], '#ffd21f', o);
          }
        }
      };
      return me;
    });

    /* The pens: trout going round, one of them over the top every so often. */
    Rigs.register('totora_fishpen', function (spec, ctx) {
      var hx = spec.hx || 6, hz = spec.hz || 8, seed = spec.seed || 0, me = { radius: 16, at: spec.p, kind: 'totora_fishpen', last: -1 };
      var trout = function (pen, f, i, t) {
        pen.part(f, 'box', [0, 0, 0], [0.5, 0.9, 2.2], ['#a8d8e8', '#ff9a6a', '#ffd86a'][i % 3], { dec: 'totora_scale', dw: 1 });
        pen.part(f, 'box', [0, -0.1, 1.2], [0.42, 0.7, 0.5], '#fff2dc');
        pen.part(child(f, [0, 0, -1.1], 0, Math.sin(t * 13 + i) * 0.5, 0), 'box', [0, 0, -0.4], [0.14, 1.2, 0.8], '#ff7d1c');
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 170) return;
        var i, y = spec.p[1];
        for (i = 0; i < 9; i++) {
          var a = t * (0.5 + (i % 3) * 0.12) * (i % 2 ? 1 : -1) + i * 1.7 + seed, k = 0.45 + 0.5 * hash(i + seed), dir = i % 2 ? 1 : -1;
          trout(pen, Rigs.frame([spec.p[0] + Math.cos(a) * hx * k, y - 0.55, spec.p[2] + Math.sin(a) * hz * k], Math.atan2(-Math.sin(a) * hx * dir, Math.cos(a) * hz * dir), 0.8), i, t);
        }
        var P = 3.4, slot = Math.floor(t / P), u = (t - slot * P) / 0.95, x0 = (hash(slot * 1.9 + seed) - 0.5) * hx * 1.4, z0 = (hash(slot * 2.7 + seed) - 0.5) * hz * 1.4, h = hash(slot * 4.3) * TAU;
        var x1 = clamp(x0 + Math.sin(h) * 4, -hx, hx), z1 = clamp(z0 + Math.cos(h) * 4, -hz, hz);
        if (u < 1) {
          var f = child(Rigs.frame([spec.p[0] + lerp(x0, x1, u), y + Math.sin(u * Math.PI) * 4.6 - 0.4, spec.p[2] + lerp(z0, z1, u)], Math.atan2(x1 - x0, z1 - z0), 1.1), [0, 0, 0], (u - 0.5) * 2.4, 0, Math.sin(t * 20) * 0.2);
          trout(pen, f, slot, t);
        }
        [[x0, z0, u], [x1, z1, u - 1]].forEach(function (q) {
          if (q[2] < 0 || q[2] > 1) return;
          for (var j = 0; j < 6; j++) {
            var a = j * TAU / 6, r = 0.4 + q[2] * 1.7;
            pen.part(Rigs.frame([spec.p[0] + q[0] + Math.cos(a) * r, y + Math.sin(q[2] * Math.PI) * 1.3, spec.p[2] + q[1] + Math.sin(a) * r], a, 1), 'box', [0, 0, 0], [0.3, 0.4, 0.3], '#ffffff', { a: 0.85 * (1 - q[2]) });
          }
        });
        if (slot !== me.last && u < 0.3) { me.last = slot; if (ctx.sound && seen(ctx, spec.p, 34)) ctx.sound('br_totora_wade', spec.p, 1.2); }
      };
      return me;
    });

    // somebody with a rod, and what it is they have on the end of it
    Rigs.register('totora_fisher', function (spec) {
      var seed = spec.seed || 0, me = { radius: 16, at: spec.p, kind: 'totora_fisher' }, L = looks(seed + 0.5);
      me.draw = function (pen, t) {
        var M = global.Mannequin;
        if (!M || pen.away(spec.p) > 190) return;
        var P = 13, u = frac(t / P + seed * 0.21), tug = u > 0.62 && u < 0.8 ? Math.sin(t * 22) * 0.12 : 0, up = u > 0.8 ? smooth((u - 0.8) / 0.08) * (1 - smooth((u - 0.94) / 0.06)) : 0;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1);
        var o = M.merge(M.idle(t, seed), { aimL: [0.4, 1.5 + up, 1.3], aimR: [-0.3, 1.3 + up * 0.8, 1.0], lean: 0.05 - up * 0.3, t: t, hat: 'sunhat', hatColour: '#ffe9a8', band: L.hatColour, kit: L.kit });
        person(pen, f, o);
        var butt = point(f, [0.1, 3.2 + up, 1.1]), tip = point(f, [0.1, 6.0 + up * 5 + tug, 7.4 - up * 2.6]), end = up > 0.05 ? [tip[0], tip[1] - 3.4, tip[2]] : point(f, [0.3, -0.7 - (u > 0.62 ? 0.3 : 0), 9.6]);
        pen.rod(butt, tip, 0.16, '#8f5c34', null, 'box'); pen.rod(tip, end, 0.05, '#ffffff', null, 'box');
        if (up < 0.05) pen.part(Rigs.frame(end, 0, 1), 'box', [0, 0.15 + Math.sin(t * 2) * 0.08, 0], [0.5, 0.5, 0.5], '#d8203a');
        else {
          var g = child(Rigs.frame(end, 0.5, 1), [0, 0, 0], 0, 0, Math.sin(t * 15) * 0.3), what = Math.floor(t / P + seed * 0.21) % 3;
          if (what === 1) { pen.part(g, 'box', [0, -0.6, 0], [0.7, 1.4, 0.7], '#3a4a2a'); pen.part(g, 'box', [0.45, -1.2, 0], [1.5, 0.5, 0.7], '#3a4a2a'); }
          else { pen.part(g, 'box', [0, -0.9, 0], [0.8, 2.0, 0.45], what ? '#ffd86a' : '#ff9a6a', { dec: 'totora_scale', dw: 1 }); pen.part(g, 'box', [0, -2.1, 0], [1.1, 0.6, 0.2], '#ff7d1c'); }
        }
      };
      return me;
    });

    // people on the steps of the stand: they do a wave, and go off for a goal
    Rigs.register('totora_fans', function (spec, ctx) {
      var n = spec.n || 3, seed = spec.seed || 0, me = { radius: 14, at: spec.p, kind: 'totora_fans', party: -100 };
      me.event = function (kind) { if (kind === 'flag_capture') { me.party = Rigs.clock(); say(me, ctx, 'cheer', me.party, 2, 120, 1); } };
      me.draw = function (pen, t) {
        var M = global.Mannequin;
        if (!M || pen.away(spec.p) > 210) return;
        for (var i = 0; i < n; i++) {
          var x = (i - (n - 1) / 2) * 2.7, f = Rigs.frame([spec.p[0] + x, spec.p[1], spec.p[2] + 0.5], spec.yaw || 0, 1), s = seed + i * 1.9, L = looks(s);
          var wave = frac(t * 0.13 - (spec.p[0] + x) * 0.012), o;
          if (t - me.party < 7 || (matchMood && matchMood(t) > 0.4)) o = M.cheer(t, s);
          else if (wave < 0.07) { var k = Math.sin(wave / 0.07 * Math.PI); o = { la: -3.0 * k, ra: -3.0 * k, lx: 0.2, rx: 0.2, sit: 'chair', seat: 1.6, sitK: 1 - k }; }
          else o = M.merge(M.idle(t, s), { sit: 'chair', seat: 1.6 }, i % 2 ? M.clap(t * (hash(Math.floor(t / 4 + s)) > 0.6 ? 1 : 0), s) : M.sip(t, s), i % 2 ? {} : { hold: CUP });
          o.t = t; o.hat = L.hat; o.hatColour = L.hatColour; o.band = L.band; o.kit = i % 2 ? [{ k: 'scarf', c: TEAM[spec.team] || CLOTH[0] }] : [];
          person(pen, f, o, pen.near);
        }
      };
      return me;
    });

    // ======================================================= the lake itself
    /* It knows you are in it.  Every step in the shallows sends out a ring;
       on the reeds, the mat goes down a little under you and a few straws
       jump.  Everybody's feet, not only yours. */
    Rigs.register('totora_ripples', function (spec, ctx) {
      var me = { radius: 1e6, at: spec.p, kind: 'totora_ripples', rings: [], feet: {} }, W = spec.p[1], cx = spec.p[0];
      me.update = function (dt, t) {
        var v = ctx.viewer ? ctx.viewer() : null, eye = v && v.eye, list = ctx.players ? ctx.players() : [];
        for (var i = 0; i < list.length; i++) {
          var p = list[i], q = p && p.pos;
          if (!q || (eye && dist(eye, q) > 95)) continue;
          var id = p.id === undefined ? i : p.id, last = me.feet[id];
          if (!last) { me.feet[id] = [q[0], q[1], q[2], 0]; continue; }
          var moved = Math.hypot(q[0] - last[0], q[2] - last[2]), wet = q[1] < W - 0.2 && q[1] > -0.4, reeds = Math.abs(q[0] - cx) > 175 && q[1] > 1.8 && q[1] < 5.2;
          if (last[1] > W + 2 && wet) { me.rings.push({ p: [q[0], W, q[2]], t: t, k: 'splash' }); if (ctx.sound) ctx.sound('br_totora_splash', q, 0.7); last[1] = q[1]; }
          if (moved < 2.6) { if (wet && t - last[3] > 1.6) { last[3] = t; me.rings.push({ p: [q[0], W, q[2]], t: t, k: 'still' }); } continue; }
          me.feet[id] = [q[0], q[1], q[2], t];
          if (moved > 12) continue;
          if (!wet && !reeds) continue;
          me.rings.push({ p: [q[0], wet ? W : q[1], q[2]], t: t, k: wet ? 'wade' : 'reeds' });
          if (ctx.sound && t - (me.heard || 0) > 0.24 && (!eye || dist(eye, q) < 36)) { me.heard = t; ctx.sound(wet ? 'br_totora_wade' : 'br_totora_reeds', q, 0.6); }
        }
        while (me.rings.length && (me.rings.length > 70 || t - me.rings[0].t > 2.2)) me.rings.shift();
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < me.rings.length; i++) {
          var r = me.rings[i], u = (t - r.t) / 2.0, f = Rigs.frame(r.p, i * 0.7, 1), j;
          if (u < 0 || u > 1) continue;
          if (r.k === 'reeds') {
            if (u > 0.45) continue;
            pen.part(f, 'box', [0, 0.1, 0], [2.6 - u * 2, 0.03, 2.6 - u * 2], '#8a5a14', { a: 0.3 * (1 - u * 2.2) });
            for (j = 0; j < 3; j++) pen.part(f, 'box', [Math.sin(j * 2.1) * (0.8 + u * 3), 0.2 + Math.sin(u * 7) * 0.7, Math.cos(j * 2.1) * (0.8 + u * 3)], [0.09, 0.09, 0.8], '#ffe59a', { ry: j * 2.1, rx: u * 9 });
            continue;
          }
          var d = (r.k === 'splash' ? 3 : 1.6) + u * (r.k === 'splash' ? 13 : r.k === 'still' ? 4 : 7.5);
          pen.part(f, 'torus', [0, 0.04, 0], [d, 0.16, d], '#ffffff', { a: (r.k === 'still' ? 0.26 : 0.46) * (1 - u) });
          if (r.k !== 'still') pen.part(f, 'torus', [0, 0.03, 0], [d * 0.6, 0.14, d * 0.6], '#dff6ff', { a: 0.34 * (1 - u) });
          for (j = 0; r.k !== 'still' && u < 0.4 && j < (r.k === 'splash' ? 9 : 4); j++) {
            var a = j * 2.4 + i, h = r.k === 'splash' ? 4.4 : 1.3, v = u / 0.4;
            pen.part(f, 'box', [Math.cos(a) * (0.6 + v * 1.6), Math.sin(v * Math.PI) * h * (0.6 + hash(j + i) * 0.4), Math.sin(a) * (0.6 + v * 1.6)], [0.3, 0.34, 0.3], '#f0fbff', { a: 0.9 * (1 - v), rx: v * 4 });
          }
        }
      };
      return me;
    });

    /* The reeds round the edge, near whoever is looking: gusts go through
       them in waves, and they lean out of the way of a shot. */
    Rigs.register('totora_sway', function (spec) {
      var hx = spec.hx, hz = spec.hz, cx = spec.p[0], cz = spec.p[2], list = [], i, N = 1500, per = 4 * (hx + hz);
      var CC = ['#96c832', '#b8dc48', '#78a834', '#a4cc3a', '#d9c25a'];
      for (i = 0; i < N; i++) {
        var s = (i + hash(i * 1.7)) / N * per, off = 1.4 - hash(i * 3.1) * 7.5, x, z;
        if (s < 2 * hx) { x = -hx + s; z = -hz - off; } else if (s < 2 * hx + 2 * hz) { x = hx + off; z = -hz + s - 2 * hx; }
        else if (s < 4 * hx + 2 * hz) { x = hx - (s - 2 * hx - 2 * hz); z = hz + off; } else { x = -hx - off; z = hz - (s - 4 * hx - 2 * hz); }
        if (z < -hz + 9 && Math.abs(x) < 158) continue;                 // cut low, for the view of the pitch
        list.push([cx + x, cz + z, 5.6 + hash(i * 5.3) * 4.4, CC[i % 5], hash(i * 7.9), i % 3 === 0]);
      }
      var me = { radius: 1e6, at: spec.p, kind: 'totora_sway' };
      me.draw = function (pen, t) {
        var e = pen.eye;
        if (!e || e[1] < -2) return;
        for (var i = 0; i < list.length; i++) {
          var r = list[i], dx = r[0] - e[0], dz = r[1] - e[2], d = dx * dx + dz * dz;
          if (d > 5200) continue;
          var gust = Math.sin(t * 1.3 - (r[0] * 0.05 + r[1] * 0.035)) * 0.5 + 0.5, a = 0.05 + gust * 0.2 + Math.sin(t * 3.1 + r[4] * 9) * 0.03, h = r[2];
          var f = child(Rigs.frame([r[0], 0.4, r[1]], 0.9 + r[4] * 0.6, 1), [0, 0, 0], a * 0.5, 0, (r[4] - 0.5) * 0.16);
          pen.part(f, 'box', [0, h * 0.3, 0], [0.4, h * 0.6, 0.3], r[3]);
          f = child(f, [0, h * 0.59, 0], a, 0, 0);
          pen.part(f, 'box', [0, h * 0.2, 0], [0.32, h * 0.42, 0.26], r[3]);
          if (r[5]) pen.part(f, 'box', [0, h * 0.44, 0], [0.62, 1.4, 0.62], '#8a4f22');
        }
      };
      return me;
    });

    // reed boats at their moorings
    Rigs.register('totora_moored', function (spec) {
      var seed = spec.seed || 0, k = spec.k || 0, me = { radius: 10, at: spec.p, kind: 'totora_moored' };
      me.draw = function (pen, t) {
        var d = pen.away(spec.p);
        if (d > 260) return;
        var f = child(Rigs.frame([spec.p[0], spec.p[1] + Math.sin(t * 0.9 + seed) * 0.12, spec.p[2]], spec.yaw || 0, 1), [0, 0, 0], Math.sin(t * 0.7 + seed) * 0.02, 0, Math.sin(t * 0.8 + seed * 2) * 0.035);
        reedBoat(pen, f, 11, CLOTH[k % 7], k % 3 === 0 && d < 150, d < 80);
        if (k % 2) { pen.part(f, 'box', [0.2, 1.4, -1.6], [1.5, 1.0, 1.6], '#b98350'); pen.part(f, 'box', [0, 1.5, 1.6], [0.2, 0.2, 5.0], '#8f5c34', { ry: 0.3 }); }
        else pen.part(f, 'box', [0, 1.3, 0.4], [1.8, 0.8, 2.6], CLOTH[(k + 3) % 7], AGUAYO[k % 3]);
      };
      return me;
    });

    // flamingos (static/js/game/fauna.js: boxes to the last feather), and ducks
    Rigs.register('totora_flock', function (spec, ctx) {
      if (!global.Fauna) return null;
      return global.Fauna.Flock(spec, ctx, { kind: 'flamingo', n: spec.n || 7, area: spec.area, y: spec.p[1], r: 40, alt: 24, shy: 15, look: function () { return { scale: 1.25 }; } });
    });
    Rigs.register('totora_ducks', function (spec, ctx) {
      if (!global.Fauna) return null;
      var rx = spec.rx || 16, rz = spec.rz || 9;
      return global.Fauna.Flock(spec, ctx, { kind: 'duck', n: 5, mode: 'swim', y: spec.p[1] + 0.1, water: spec.p[1] + 0.1, r: 16, alt: 12, shy: 8,
                                             area: [spec.p[0] - rx, spec.p[0] + rx, spec.p[2] - rz, spec.p[2] + rz], look: function (i) { return { scale: i ? 0.72 : 1.1 }; } });
    });

    /* Frogs of a size you could pick up, on the pads: off to the next one
       now and then, and into the water when you come wading. */
    var sitFrog = function (pen, f, c, d, breath) {
      pen.part(f, 'box', [0, 0.42, -0.1], [1.3, 0.7, 1.4], c); pen.part(f, 'box', [0, 0.72, 0.42], [1.25, 0.5, 0.8], c); pen.part(f, 'box', [0, 0.3 , 0.5], [1.0, 0.36 + breath * 0.2, 0.7], '#fff2b8');
      for (var s = -1; s <= 1; s += 2) {
        pen.part(f, 'box', [s * 0.4, 1.06, 0.5], [0.42, 0.36, 0.42], c); pen.part(f, 'box', [s * 0.42, 1.08, 0.73], [0.26, 0.24, 0.06], '#141014');
        pen.part(f, 'box', [s * 0.8, 0.3, -0.3], [0.42, 0.5, 1.1], d); pen.part(f, 'box', [s * 0.62, 0.16, 0.7], [0.3, 0.3, 0.42], d);
      }
    };
    Rigs.register('totora_padfrogs', function (spec, ctx) {
      var P = spec.spots || [], n = Math.min(3, P.length - 1), seed = spec.seed || 0, me = { radius: 22, at: spec.p, kind: 'totora_padfrogs', hid: [] };
      var SK = [['#58c04a', '#2f8a3a'], ['#ffb52e', '#d8721a'], ['#4fc8c0', '#1f8a90']];
      var where = function (i, e) { return Math.floor(hash(e * 1.31 + i * 7.7 + seed) * P.length); };
      me.update = function (dt, t) {
        for (var i = 0; i < n; i++) {
          var e = Math.floor(t / 6 + i * 0.33), at = P[where(i, e)], p = nearest(ctx, at, 9);
          if (p && !(t - (me.hid[i] || -100) < 7)) { me.hid[i] = t; if (ctx.sound) ctx.sound('br_totora_splash', at, 0.35); }
        }
        say(me, ctx, 'ribbit', t, 5 + hash(Math.floor(t / 5)) * 6, 44, 0.8);
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 130) return;
        for (var i = 0; i < n; i++) {
          var u = t / 6 + i * 0.33, e = Math.floor(u), f = u - e, a = P[where(i, e - 1)], b = P[where(i, e)], hid = t - (me.hid[i] || -100), k = clamp(f * 6 / 0.7, 0, 1);
          if (hid < 7) {
            if (hid < 0.8) for (var j = 0; j < 6; j++) pen.part(Rigs.frame([b[0] + Math.cos(j) * hid * 2, b[1] + Math.sin(hid * 3.9) * 1.6, b[2] + Math.sin(j) * hid * 2], j, 1), 'box', [0, 0, 0], [0.3, 0.3, 0.3], '#ffffff', { a: 1 - hid });
            continue;
          }
          var moving = k < 1 && (a[0] !== b[0] || a[2] !== b[2]), yaw = moving || (a[0] !== b[0]) ? Math.atan2(b[0] - a[0], b[2] - a[2]) : i * 2;
          var at = moving ? [lerp(a[0], b[0], k), lerp(a[1], b[1], k) + Math.sin(k * Math.PI) * 3.4, lerp(a[2], b[2], k)] : b;
          sitFrog(pen, child(Rigs.frame(at, yaw, 1.15), [0, 0, 0], moving ? (k - 0.5) * 1.2 : 0, 0, 0), SK[i % 3][0], SK[i % 3][1], Math.abs(Math.sin(t * 2.4 + i)));
        }
      };
      return me;
    });

    /* Three condors on the wind.  They have no interest in you at all until
       you pick up a flag, and then one of them comes down to look. */
    Rigs.register('totora_condors', function (spec, ctx) {
      var n = spec.n || 3, R0 = spec.r || 140, me = { radius: 1e6, at: spec.p, kind: 'totora_condors' }, birds = [], i;
      for (i = 0; i < n; i++) birds.push({ p: [spec.p[0] + Math.cos(i * 2.1) * R0, spec.p[1] + i * 7, spec.p[2] + Math.sin(i * 2.1) * R0], yaw: 0, roll: 0, flap: 0 });
      me.update = function (dt, t) {
        var out = (ctx.flagSpots ? ctx.flagSpots() : []).filter(function (f) { return f.state === 'carried' && f.pos; });
        for (var i = 0; i < n; i++) {
          var b = birds[i], who = out[i], a = t * (0.09 + i * 0.016) + i * 2.1, tgt, sp;
          if (who) { var q = t * 0.7 + i; tgt = [who.pos[0] + Math.cos(q) * 20, Math.max(who.pos[1], 0) + 30, who.pos[2] + Math.sin(q) * 20]; sp = 34; }
          else { tgt = [spec.p[0] + Math.cos(a) * R0 * (0.8 + 0.3 * Math.sin(t * 0.05 + i)), spec.p[1] + i * 8 + Math.sin(t * 0.17 + i) * 7, spec.p[2] + Math.sin(a) * R0 * 0.8]; sp = 17; }
          var d = dist(tgt, b.p), step = Math.min(d, sp * dt), y0 = b.yaw;
          if (d > 0.5) {
            for (var k = 0; k < 3; k++) b.p[k] += (tgt[k] - b.p[k]) / d * step;
            b.yaw = approachAngle(b.yaw, Math.atan2(tgt[0] - b.p[0], tgt[2] - b.p[2]), 1.6, dt);
          }
          b.roll = approach(b.roll, clamp((b.yaw - y0) / Math.max(dt, 1e-3) * -0.5, -0.6, 0.6), 2, dt);
          b.flap = approach(b.flap, tgt[1] > b.p[1] + 6 || Math.sin(t * 0.3 + i * 2) > 0.92 ? 1 : 0, 2, dt);
        }
      };
      me.draw = function (pen, t) {
        for (var i = 0; i < n; i++) {
          var b = birds[i], K = '#231a1c', f = child(Rigs.frame(b.p, b.yaw, 1.5), [0, 0, 0], 0.05, 0, b.roll), beat = Math.sin(t * 5 + i) * 0.5 * b.flap + 0.1, s, j;
          pen.part(f, 'box', [0, 0, 0], [1.5, 1.2, 4.2], K, FEATHER); pen.part(f, 'box', [0, 0.25, 2.1], [1.5, 1.2, 0.8], '#ffffff'); pen.part(f, 'box', [0, 0.35, 2.9], [0.8, 0.8, 1.1], '#d8705a');
          pen.part(f, 'box', [0, 0.25, 3.7], [0.4, 0.45, 0.8], '#ffeeb8'); pen.part(f, 'box', [0, 0.85, 2.9], [0.3, 0.5, 0.9], '#a83030'); pen.part(f, 'box', [0, 0, -2.8], [2.0, 0.24, 2.2], K, FEATHER);
          for (s = -1; s <= 1; s += 2) {
            var w = child(f, [s * 0.6, 0.35, 0.3], 0, 0, s * beat);
            pen.part(w, 'box', [s * 2.3, 0, 0], [4.6, 0.3, 2.9], K, FEATHER); pen.part(w, 'box', [s * 2.6, 0.17, -0.5], [3.6, 0.1, 1.5], '#f4f0ea');
            var v = child(w, [s * 4.5, 0, 0], 0, 0, s * (beat * 0.6 + 0.12));
            pen.part(v, 'box', [s * 1.6, 0, 0], [3.3, 0.24, 2.6], K, FEATHER);
            for (j = 0; j < 5; j++) pen.part(v, 'box', [s * 4.1, 0.05 * j, 1.0 - j * 0.52], [2.4, 0.12, 0.38], K, { rz: s * 0.2, ry: s * (0.24 - j * 0.12) });
          }
        }
      };
      return me;
    });

    /* The woven saucer.  Its lights go round.  Now and then, when it thinks
       nobody is looking, it does what it was woven to do. */
    Rigs.register('totora_ovni', function (spec, ctx) {
      var seed = spec.seed || 0, P = 36, me = { radius: 26, at: spec.p, kind: 'totora_ovni', last: -1 };
      me.update = function (dt, t) {
        var slot = Math.floor(t / P + seed * 0.3), u = frac(t / P + seed * 0.3);
        if (u > 0.5 && u < 0.6 && slot !== me.last) { me.last = slot; if (ctx.sound && seen(ctx, spec.p, 70)) ctx.sound('br_totora_ovni', spec.p, 1); }
      };
      me.draw = function (pen, t) {
        if (pen.away(spec.p) > 330) return;
        var f = Rigs.frame(spec.p, 0, 1), u = frac(t / P + seed * 0.3), on = clamp((u - 0.5) / 0.04, 0, 1) * clamp((0.92 - u) / 0.04, 0, 1), i;
        var RIM = [[14.1, 0], [14.1, 5], [11.1, 9.4], [5, 14.1], [0, 14.1]];
        for (i = 0; i < 20; i++) {
          var q = RIM[i % 5], sx = Math.floor(i / 5) % 2 ? -1 : 1, sz = i >= 10 ? -1 : 1, a = Math.atan2(q[1] * sz, q[0] * sx), lit = frac(a / TAU * 2 - t * (0.3 + on * 1.4)) < 0.3;
          pen.part(f, 'box', [q[0] * sx, 1.0, q[1] * sz], [0.9, 0.7, 0.9], lit ? CLOTH[i % 7] : '#8a6a24', lit ? { m: 'neon' } : null);
        }
        // who is flying it
        var h = Rigs.frame([spec.p[0], spec.p[1] + 4.3, spec.p[2]], Math.sin(t * 0.6 + seed) * 1.6, 1.0);
        pen.part(h, 'box', [0, 0.7, 0], [1.0, 1.6, 1.0], '#fff6e4', WOOL);
        llamaHead(pen, child(h, [0, 1.6, 0.1], 0, 0, 0), { coat: '#fff6e4', face: '#f0dfc0', k: 2, ear: 0.1, chew: Math.sin(t * 4), tassels: false });
        for (i = -1; i <= 1; i += 2) { pen.part(h, 'box', [i * 0.3, 3.2, -0.2], [0.1, 1.0, 0.1], '#8a98a8', { rz: -i * 0.3 }); pen.part(h, 'box', [i * 0.48, 3.75, -0.2], [0.32, 0.32, 0.32], '#ff2f8f', { m: 'neon' }); }
        if (on > 0.02) {
          for (i = 0; i < 4; i++) pen.part(f, 'box', [0, -4.4, 0], [3.4 + i * 1.4, 8.6, 3.4 + i * 1.4], '#b8ffe8', { m: 'neon', a: 0.09 * on, ry: t * 0.4 + i * 0.4 });
          // a guinea pig, going up; a guinea pig, coming down again
          var v = Math.sin(clamp((u - 0.52) / 0.4, 0, 1) * Math.PI), g = child(f, [0, -8.3 + v * 6.6, 0], Math.sin(t * 1.3) * 0.5 * v, t * 1.6 * v, Math.cos(t * 1.1) * 0.6 * v);
          pen.part(g, 'box', [0, 0.5, 0], [1.1, 1.0, 1.7], '#c8803a'); pen.part(g, 'box', [0, 0.6, 1.0], [0.9, 0.8, 0.7], '#fff6e2'); pen.part(g, 'box', [0, 0.45, 1.4], [0.5, 0.4, 0.2], '#ffb3c0');
          for (i = -1; i <= 1; i += 2) { pen.part(g, 'box', [i * 0.46, 0.74, 1.1], [0.1, 0.2, 0.2], '#141014'); pen.part(g, 'box', [i * 0.4, -0.1, 0.5 * Math.sin(t * 9)], [0.26, 0.3, 0.4], '#ffb3c0'); }
        }
      };
      return me;
    });

    // ==================================================== out on the water
    /* A reed boat ``L`` long, its deck at 0.9 over the water: two bundles, a
       deck, both ends turned up; ``head`` puts a puma on the prow. */
    var reedBoat = function (pen, f, L, c, head, fine) {
      var h = L / 2, w = L * 0.17, G = '#ffbd2e', s;
      pen.part(f, 'box', [0, 0.1, 0], [w * 1.7, 1.3, L * 0.74], '#e8981e', REEDZ);
      for (s = -1; s <= 1; s += 2) {
        pen.part(f, 'box', [s * w * 0.8, 0.7, 0], [w * 0.62, 1.3, L * 0.72], G, REEDZ);
        pen.part(f, 'box', [0, 0.95, s * h * 0.82], [w * 1.7, 1.2, L * 0.16], '#ffd25c', { rx: -s * 0.42, dec: 'totora_reedz', dw: 1 });
        pen.part(f, 'box', [0, 2.2, s * h * 1.0], [w * 1.1, 1.1, L * 0.14], '#ffe59a', { rx: -s * 0.95, dec: 'totora_reedz', dw: 1 });
        if (fine !== false) for (var i = -1; i <= 1; i++) pen.part(f, 'box', [s * w * 1.12, 0.7, i * L * 0.24], [0.12, 1.36, 0.5], c);
      }
      if (head) pumaHead(pen, child(f, [0, 3.4 + L * 0.03, h * 1.06], 0.05, 0, 0), { open: 0.4, fine: false }) ;
    };

    /* The race: four puma boats, six at the paddles and one on the drum,
       round and round the outside of the islands all afternoon.  Nobody has
       ever won by much. */
    Rigs.register('totora_race', function (spec, ctx) {
      var hx = spec.hx, hz = spec.hz, R = spec.corner || 60, cx = spec.p[0], cz = spec.p[2], y = spec.p[1];
      var A = 2 * (hx - R), B = 2 * (hz - R), Q = R * Math.PI / 2, LEN = 2 * A + 2 * B + 4 * Q;
      var COL = ['#ff2f8f', '#12c2bd', '#ff7d1c', '#8332d8'], me = { radius: 1e6, at: spec.p, kind: 'totora_race' };
      // the way round: where ``s`` along the course is, and which way it goes
      var at = function (s) {
        s = ((s % LEN) + LEN) % LEN;
        var a;
        if (s < A) return [cx - hx + R + s, cz - hz, Math.PI / 2];
        s -= A;
        if (s < Q) { a = s / R; return [cx + hx - R + Math.sin(a) * R, cz - hz + R - Math.cos(a) * R, Math.PI / 2 - a]; }
        s -= Q;
        if (s < B) return [cx + hx, cz - hz + R + s, 0];
        s -= B;
        if (s < Q) { a = s / R; return [cx + hx - R + Math.cos(a) * R, cz + hz - R + Math.sin(a) * R, -a]; }
        s -= Q;
        if (s < A) return [cx + hx - R - s, cz + hz, -Math.PI / 2];
        s -= A;
        if (s < Q) { a = s / R; return [cx - hx + R - Math.sin(a) * R, cz + hz - R + Math.cos(a) * R, -Math.PI / 2 - a]; }
        s -= Q;
        if (s < B) return [cx - hx, cz + hz - R - s, Math.PI];
        s -= B;
        a = s / R; return [cx - hx + R - Math.cos(a) * R, cz - hz + R - Math.sin(a) * R, Math.PI - a];
      };
      me.draw = function (pen, t) {
        var M = global.Mannequin;
        for (var k = 0; k < 4; k++) {
          var s = t * 24 - k * 34 + Math.sin(t * 0.07 + k * 1.9) * 26, p = at(s), side = (k % 2 ? 1 : -1) * 4.5, bob = Math.sin(t * 2.1 + k);
          var pos = [p[0] + Math.cos(p[2]) * side, y + 0.2 + bob * 0.14, p[1] - Math.sin(p[2]) * side], d = pen.away(pos);
          if (d > 620) continue;
          var surge = Math.sin(t * 6.2 + k * 0.7), f = child(Rigs.frame(pos, p[2], 1), [0, 0, surge * 0.35], bob * 0.02, 0, surge * 0.015), i, w;
          reedBoat(pen, f, 26, COL[k], false, d < 260);
          pumaHead(pen, child(f, [0, 6.4, 14.4], 0.08 + surge * 0.03, 0, 0, 0.72), { open: 0.3 + surge * 0.2, fine: d < 200, eye: ['#7dff5a', '#ffe14a', '#6ff2ff', '#ff9ad8'][k] });
          pen.part(f, 'box', [0, 3.0, 12.6], [2.8, 5.4, 2.6], '#ffbd2e', REED); pen.part(f, 'box', [0, 4.8, 12.6], [3.0, 1.0, 2.8], COL[k], AGUAYO[k % 3]);
          pen.part(f, 'box', [0, 4.4, -13.0], [1.0, 5.0, 1.0], '#ffbd2e', REED); pen.part(f, 'box', [0, 7.0, -13.6 + surge * 0.3], [0.9, 1.2, 2.6], '#d8881a');
          pen.part(f, 'box', [0, 8.6, -12.9], [0.14, 3.4, 0.14], '#5d3a20'); pen.part(child(f, [0, 9.4, -13.0], 0, Math.sin(t * 5 + k) * 0.4, 0), 'box', [0, 0, -1.4], [0.1, 1.8, 2.8], COL[k]);
          if (d < 330 && M) {
            var pull = frac(t * 0.99 + k * 0.11);
            for (i = 0; i < 6; i++) {
              var sd = i % 2 ? 1 : -1, g = child(f, [sd * 1.5, 1.0, 6.6 - Math.floor(i / 2) * 5.0], 0, 0, 0), st = Math.sin(pull * TAU);
              var o = { sit: 'chair', seat: 0.5, lean: 0.12 + st * 0.3, aimL: [0.4 * sd + 0.2, 1.7, 1.2 + st * 0.7], aimR: [0.4 * sd - 0.2, 1.1, 1.0 + st * 0.7], t: t, hat: chullo, hatColour: COL[k], band: '#fff6e2' };
              person(pen, g, o, d < 90);
              pen.rod(point(g, [sd * 0.6, 3.8, 1.2 + st * 0.8]), point(g, [sd * 2.5, -1.2 + Math.max(0, Math.cos(pull * TAU)) * 1.4, 0.8 - st * 2.2]), 0.18, '#8f5c34', null, 'box');
              pen.part(child(g, [sd * 2.6, -1.0 + Math.max(0, Math.cos(pull * TAU)) * 1.4, 0.7 - st * 2.3], 0, 0, 0), 'box', [0, 0, 0], [0.24, 1.5, 0.9], COL[k]);
            }
            var dr = child(f, [0, 1.0, -8.4], 0, 0, 0);
            person(pen, dr, { la: -1.1 - Math.max(0, surge) * 0.7, ra: -1.1 - Math.max(0, -surge) * 0.7, t: t, hat: 'bowler', hatColour: '#241c1e' }, d < 90);
            pen.part(dr, 'cyl', [0, 1.8, 1.7], [2.2, 1.7, 2.2], '#d8203a'); pen.part(dr, 'cyl', [0, 2.7, 1.7], [2.0, 0.12, 2.0], '#fff6e2');
          }
          // the water it throws, and the wake behind it
          for (i = 0; i < (d < 300 ? 7 : 3); i++) {
            var u = frac(t * 1.3 + i / 7), sd2 = i % 2 ? 1 : -1;
            pen.part(f, 'box', [sd2 * (2.0 + u * 3.4), 0.3 + Math.sin(u * Math.PI) * 1.4, 12.0 - u * 7], [0.8 * (1 - u) + 0.2, 0.6, 1.2], '#ffffff', { a: 0.8 * (1 - u) });
          }
          for (i = 1; i < 8; i++) for (w = -1; w <= 1; w += 2) {
            var q = at(s - 12 - i * 6.5), v = 1.6 + i * 1.15;
            pen.part(Rigs.frame([q[0] + Math.cos(q[2]) * (side + w * v), y + 0.03, q[1] - Math.sin(q[2]) * (side + w * v)], q[2] + w * 0.22, 1), 'box', [0, 0, 0], [0.5, 0.06, 7.0], '#ffffff', { a: 0.5 * (1 - i / 8) });
          }
        }
      };
      return me;
    });

    /* The ferry: a barge, one bus, and everybody who was on the bus. */
    Rigs.register('totora_ferry', function (spec, ctx) {
      var span = spec.span || 380, P = 150, me = { radius: 1e6, at: spec.p, kind: 'totora_ferry' }, where = { at: spec.p };
      var pose = function (t) {
        var u = frac(t / P), k = u < 0.46 ? smooth(u / 0.46) : u < 0.5 ? 1 : u < 0.96 ? 1 - smooth((u - 0.5) / 0.46) : 0;
        var turn = u < 0.46 ? 0 : u < 0.5 ? smooth((u - 0.46) / 0.04) : u < 0.96 ? 1 : 1 - smooth((u - 0.96) / 0.04);
        return { x: spec.p[0] - span + 2 * span * k, yaw: Math.PI / 2 + turn * Math.PI };
      };
      me.update = function (dt, t) {
        var q = pose(t); where.at = [q.x, 6, spec.p[2]];
        say(where, ctx, 'honk', t, 16, 150, 1.2);
      };
      me.draw = function (pen, t) {
        var q = pose(t), p = [q.x, spec.p[1] + Math.sin(t * 0.8) * 0.15, spec.p[2]], d = pen.away(p), i, s, M = global.Mannequin;
        if (d > 700) return;
        var f = child(Rigs.frame(p, q.yaw, 1), [0, 0, 0], Math.sin(t * 0.7) * 0.012, 0, Math.sin(t * 0.9) * 0.02);
        for (i = 0; i < 5; i++) pen.part(f, 'box', [0, 0.6, -16 + i * 8], [15, 2.0, 7.8], i % 2 ? '#a5713f' : '#b98350', { st: 1 });
        for (s = -1; s <= 1; s += 2) {
          pen.part(f, 'box', [s * 7.6, 2.1, 0], [0.6, 1.2, 38], '#d8203a'); pen.part(f, 'box', [s * 7.9, 0.6, 0], [0.8, 1.2, 36], '#1b1d20');
          pen.part(f, 'box', [0, 2.6, s * 19.6], [13.5, 0.5, 5.4], '#8a98a8', { rx: s * -0.5, m: 'metal' });
        }
        // the bus
        var b = child(f, [0, 1.6, 0.6], 0, 0, Math.sin(t * 1.9) * 0.012);
        pen.part(b, 'box', [0, 5.2, 0], [7.6, 7.4, 23.0], '#f8f4e8');
        pen.part(child(b, [3.82, 5.2, 0], 0, Math.PI / 2, 0), 'box', [0, 0, 0], [23.0, 7.4, 0.1], '#f8f4e8', { dec: 'totora_bus' });
        pen.part(child(b, [-3.82, 5.2, 0], 0, -Math.PI / 2, 0), 'box', [0, 0, 0], [23.0, 7.4, 0.1], '#f8f4e8', { dec: 'totora_bus' });
        pen.part(b, 'box', [0, 6.6, 11.55], [6.6, 3.0, 0.2], '#1d3248'); pen.part(b, 'box', [0, 3.6, 11.6], [7.0, 1.6, 0.3], '#d8203a'); pen.part(b, 'box', [0, 9.4, 11.4], [5.4, 0.9, 0.6], '#ffd21f', { m: 'neon' });
        for (s = -1; s <= 1; s += 2) {
          pen.part(b, 'box', [s * 2.7, 3.5, 11.8], [1.1, 0.9, 0.2], '#fff6c0', { m: 'neon' });
          for (i = -1; i <= 1; i += 2) { pen.part(b, 'cyl', [s * 3.5, 1.4, i * 7.4], [2.9, 1.1, 2.9], '#1b1d20', { rz: Math.PI / 2 }); pen.part(b, 'cyl', [s * 3.6, 1.4, i * 7.4], [1.3, 1.12, 1.3], '#c8d2dc', { rz: Math.PI / 2 }); }
        }
        // what is on the roof: sacks, a bicycle, a dog who has done this before
        pen.part(b, 'box', [0, 9.15, -1.4], [6.8, 0.4, 19.0], '#8a98a8', { m: 'metal' });
        [[-1.6, 6.0, '#ff2f8f', 3.0], [1.7, 5.4, '#12c2bd', 2.6], [-1.4, 1.6, '#ffd21f', 2.8], [1.5, -2.4, '#b98350', 3.4], [-1.6, -6.6, '#ff7d1c', 3.0]].forEach(function (g, j) {
          pen.part(b, 'box', [g[0], 10.4, g[1]], [2.9, 2.2, g[3]], g[2], j % 2 ? AGUAYO[j % 3] : null);
        });
        var dog = child(b, [1.4, 9.4, 1.6], 0, Math.sin(t * 0.4) * 0.8, 0);
        pen.part(dog, 'box', [0, 1.4, 0], [1.1, 1.1, 2.2], '#c8803a'); pen.part(dog, 'box', [0, 2.5, 1.2], [1.0, 1.0, 1.1], '#c8803a'); pen.part(dog, 'box', [0, 2.3, 1.9], [0.6, 0.5, 0.6], '#fff6e2');
        pen.part(dog, 'box', [0, 2.35, 2.22], [0.26, 0.2, 0.1], '#141014'); pen.part(dog, 'box', [0, 2.1, -1.2], [0.24, 0.24, 1.2], '#c8803a', { rx: 0.7, ry: Math.sin(t * 9) * 0.5 });
        for (s = -1; s <= 1; s += 2) { pen.part(dog, 'box', [s * 0.4, 3.0, 1.0], [0.28, 0.6 , 0.24], '#6a4020', { rz: s * 0.3 }); pen.part(dog, 'box', [s * 0.36, 0.5, 0.8], [0.3, 1.0, 0.3], '#c8803a'); pen.part(dog, 'box', [s * 0.36, 0.5, -0.8], [0.3, 1.0, 0.3], '#c8803a'); }
        if (M && d < 300) {
          for (i = 0; i < 5; i++) {
            var g = child(f, [i % 2 ? 5.7 : -5.7, 1.6, -13 + i * 6.6], 0, i % 2 ? Math.PI / 2 : -Math.PI / 2, 0), L = looks(i * 2.3 + 1);
            var o = M.merge(M.idle(t, i), i === 2 ? (M.wave ? M.wave(t, 'r') : {}) : i % 2 ? M.talk(t, i) : {}, { t: t, hat: L.hat, hatColour: L.hatColour, band: L.band, kit: L.kit });
            person(pen, g, o, d < 100);
          }
        }
        for (i = 0; i < 6; i++) { var u = frac(t * 0.6 + i / 6); pen.part(f, 'box', [(i % 2 ? 1 : -1) * (3 + u * 5), 0.1, -20 - u * 16], [2.6, 0.1, 2.0], '#ffffff', { a: 0.6 * (1 - u) }); }
      };
      return me;
    });

    /* The match.  Frogs against Trout, nil nil, and every single attack ends
       with the ball in the lake; which is why the Trout's keeper brought a
       rod. */
    var GOALP = 30, matchMood = function (t) { var u = frac(t / GOALP); return u > 0.66 && u < 0.74 ? 1 : 0; };
    Rigs.register('totora_match', function (spec, ctx) {
      var hx = spec.hx, hz = spec.hz, me = { radius: 70, at: spec.p, kind: 'totora_match', last: -1 };
      var HOME = [[-0.62, -0.5], [-0.6, 0.42], [-0.3, -0.1], [-0.12, 0.58], [-0.06, -0.62]];
      // where the ball goes, a pass at a time; it always finishes in the lake
      var spots = function (slot) {
        var P = [[0, 0]], i;
        for (i = 0; i < 6; i++) P.push([clamp((hash(slot * 3.1 + i * 1.7) - 0.42) * 1.1 + i * 0.09, -0.8, 0.86) * hx, (hash(slot * 5.7 + i * 2.9) - 0.5) * 1.5 * hz]);
        P.push([hx * 0.9, (hash(slot * 7.7) - 0.5) * 8]);
        return P;
      };
      var ball = function (t) {
        var slot = Math.floor(t / GOALP), u = frac(t / GOALP), P = spots(slot), n = P.length - 1, wet = [hx + 9, (hash(slot * 2.2) - 0.5) * 14];
        if (u < 0.62) {
          var v = u / 0.62 * n, i = Math.min(n - 1, Math.floor(v)), k = smooth((v - i) / 0.8), hop = Math.sin(clamp((v - i) / 0.8, 0, 1) * Math.PI) * (hash(slot + i * 1.3) * 3.4 + 0.3);
          return [lerp(P[i][0], P[i + 1][0], k), 0.6 + hop, lerp(P[i][1], P[i + 1][1], k), 0];
        }
        if (u < 0.68) { var a = (u - 0.62) / 0.06; return [lerp(P[n][0], wet[0], a), 0.6 + Math.sin(a * Math.PI) * 8, lerp(P[n][1], wet[1], a), 1]; }       // over the bar
        if (u < 0.86) return [wet[0], -1.0 + Math.sin(t * 3) * 0.15, lerp(wet[1], 3, smooth((u - 0.7) / 0.14)), 2];                                            // bobbing; hooked
        var b = (u - 0.86) / 0.14, c = smooth(b); return [lerp(wet[0], 0, c), lerp(-1, 0.6, c) + Math.sin(b * Math.PI) * 15, lerp(3, 0, c), 3];                  // and cast back in
      };
      me.update = function (dt, t) {
        var slot = Math.floor(t / GOALP), u = frac(t / GOALP);
        if (u > 0.68 && u < 0.72 && slot !== me.last) { me.last = slot; if (ctx.sound && seen(ctx, spec.p, 150)) { ctx.sound('br_totora_splash', spec.p, 1.6); ctx.sound('br_totora_whistle', spec.p, 1.2); } }
      };
      me.draw = function (pen, t) {
        var M = global.Mannequin;
        if (pen.away(spec.p) > 420) return;
        var B = ball(t), u = frac(t / GOALP), i, k, y = spec.p[1], near = pen.away(spec.p) < 200;
        var bf = Rigs.frame([spec.p[0] + B[0], y + B[1], spec.p[2] + B[2]], t * 5, 1);
        pen.part(bf, 'box', [0, 0, 0], [1.1, 1.1, 1.1], '#ffffff', { rx: t * 7 }); pen.part(bf, 'box', [0, 0, 0], [0.5, 1.16, 0.5], '#1b1d20', { rx: t * 7 }); pen.part(bf, 'box', [0, 0, 0], [0.5, 0.5, 1.16], '#1b1d20', { rx: t * 7 });
        if (B[3] === 2 && u < 0.71) for (i = 0; i < 8; i++) { var q = (u - 0.68) / 0.03; pen.part(bf, 'box', [Math.cos(i) * q * 3, Math.sin(clamp(q, 0, 1) * Math.PI) * 4 + 0.4, Math.sin(i) * q * 3], [0.5, 0.7, 0.5], '#ffffff', { a: clamp(1.2 - q, 0, 1) }); }
        if (!M) return;
        for (k = 0; k < 2; k++) {
          for (i = 0; i < HOME.length; i++) {
            var lag = 0.35 + hash(i * 3.3 + k) * 0.5, b0 = ball(t - lag), b1 = ball(t - lag - 0.12), pull = 0.3 + 0.32 * hash(i * 5.1 + k * 7), side = k ? -1 : 1;
            var pos = function (b) {
              var out = b[3] > 0, bx = clamp(b[0], -hx + 4, hx - 4), bz = clamp(b[2], -hz + 3, hz - 3);
              return [lerp(HOME[i][0] * hx * side, bx, out ? 0.12 : pull), lerp(HOME[i][1] * hz * side, bz, out ? 0.12 : pull)];
            };
            var a = pos(b0), z = pos(b1), dx = a[0] - z[0], dz = a[1] - z[1], v = Math.hypot(dx, dz) / 0.12;
            var yaw = v > 1.5 ? Math.atan2(dx, dz) : Math.atan2(B[0] - a[0], B[2] - a[1]), o;
            if (v > 1.5) o = M.run(t * clamp(6 + v * 0.5, 6, 13) + i * 1.7, clamp(v / 9, 0.3, 1));
            else o = u > 0.68 && u < 0.86 ? (i % 2 ? { la: -2.7, ra: -2.7, lx: -0.2, rx: -0.2, nod: 0.3 } : M.idle(t, i)) : M.idle(t, i + k * 3);          // hands on heads, every time
            o = M.merge(o, { t: t, hat: 'headband', hatColour: k ? '#ff9a6a' : '#58c04a', kit: [{ k: 'vest', c: k ? '#ff7d1c' : '#2f9a3a' }] });
            person(pen, Rigs.frame([spec.p[0] + a[0], y, spec.p[2] + a[1]], yaw, 1), o, near);
          }
        }
        // the Frogs' keeper, who takes it seriously; and the other one
        var gk = Rigs.frame([spec.p[0] - hx + 2.4, y, spec.p[2] + clamp(B[2] * 0.3, -4.5, 4.5)], Math.PI / 2, 1);
        person(pen, gk, M.merge(M.idle(t, 9), { spread: 0.18, la: -0.9, ra: -0.9, lx: 0.6, rx: 0.6, bob: -0.15, t: t, hat: 'cap', hatColour: '#ffd21f', kit: [{ k: 'vest', c: '#ffd21f' }] }), near);
        var hooked = u > 0.72 && u < 0.86, cast = u >= 0.86 && u < 0.93 ? (u - 0.86) / 0.07 : 0, fy = Math.PI / 2;
        var fk = child(Rigs.frame([spec.p[0] + hx - 0.6, y, spec.p[2] + 3], fy, 1), [0, 0, 0], 0, 0, 0);
        pen.part(fk, 'box', [0, 0.6, -0.4], [1.7, 1.2, 1.5], '#b98350'); pen.part(fk, 'box', [1.8, 0.5, 0], [1.0, 1.0, 1.0], '#12c2bd');
        person(pen, fk, M.merge(M.idle(t, 4), { sit: 'chair', seat: 1.2, aimL: [0.4, 1.5 + (hooked ? 0.5 : 0) + Math.sin(cast * Math.PI) * 1.4, 1.2], aimR: [-0.2, 1.3 + Math.sin(cast * Math.PI) * 1.6, 1.0], lean: hooked ? -0.2 : 0.08, t: t,
                                                 hat: 'sunhat', hatColour: '#ffe9a8', band: '#ff7d1c', kit: [{ k: 'vest', c: '#d8203a' }] }), near);
        var tip = point(fk, [0.2, 6.4 + Math.sin(cast * Math.PI) * 5, 6.0 - Math.sin(cast * Math.PI) * 9]), end = hooked || cast ? [spec.p[0] + B[0], y + B[1], spec.p[2] + B[2]] : point(fk, [0.4, -1.2, 9.5]);
        pen.rod(point(fk, [0.1, 3.0, 1.0]), tip, 0.18, '#8f5c34', null, 'box'); pen.rod(tip, end, 0.06, '#ffffff', null, 'box');
      };
      return me;
    });

    /* The band on its raft: panpipes, trumpets, the big drum; and the
       dancers on theirs, skirts out flat. */
    Rigs.register('totora_band', function (spec, ctx) {
      var me = { radius: 40, at: spec.p, kind: 'totora_band', party: -100 };
      var KIT = ['pipes', 'horn', 'drum', 'horn', 'pipes', 'cymbals'], AT = [[-7.5, -2], [-3.6, -4.4], [0.6, -5], [4.6, -4.4], [8.2, -2], [2.2, 0]];
      var HORN = function (pen, h) { pen.part(h, 'box', [0, 0.1, 0.8], [0.3, 0.3, 1.9], '#ffc62e', { m: 'metal' }); pen.part(h, 'box', [0, 0.1, 1.9], [1.1, 1.1, 0.6], '#ffd24a', { m: 'metal' }); pen.part(h, 'box', [0, -0.25, 0.7], [0.5, 0.5, 0.5], '#e8a81e', { m: 'metal' }); };
      var PLATE = function (pen, h) { pen.part(h, 'box', [0, 0.1, 0.2], [0.14, 1.5, 1.5], '#ffd24a', { m: 'metal' }); };
      me.update = function (dt, t) { if (say(me, ctx, me.turn2 ? 'banda' : 'zampona', t, me.turn2 ? 3.2 : 4.2, 95, 1)) me.turn2 = !me.turn2; };
      me.event = function (kind) { if (kind === 'flag_capture') me.party = Rigs.clock(); };
      me.draw = function (pen, t) {
        var M = global.Mannequin;
        if (!M || pen.away(spec.p) > 260) return;
        var f = Rigs.frame(spec.p, spec.yaw || 0, 1), beat = Math.sin(t * 13), hot = t - me.party < 9;
        for (var i = 0; i < KIT.length; i++) {
          var g = child(f, [AT[i][0], 0, AT[i][1]], 0, 0, 0), L = looks(i * 1.9 + 0.7), kind = KIT[i], step = Math.sin(t * 6.5 + i * 0.4);
          var o = M.merge(M.walk(t * 6.5 + i, hot ? 0.5 : 0.22), { sway: step * 0.09, t: t, hat: i % 2 ? 'bowler' : chullo, hatColour: i % 2 ? '#8c1c35' : CLOTH[i % 7], band: CLOTH[(i + 2) % 7], kit: [{ k: 'vest', c: CLOTH[(i * 2 + 1) % 7] }] });
          if (kind === 'pipes') { o.aimL = [0.22, 2.3, 0.95]; o.aimR = [-0.22 + step * 0.14, 2.3, 0.95]; o.hold = PIPES; }
          else if (kind === 'horn') { o.aimL = [0.16, 2.25, 1.2]; o.aimR = [-0.12, 2.3, 1.0]; o.hold = HORN; o.lean = -0.12 + step * 0.06; o.nod = -0.12; }
          else if (kind === 'cymbals') { var c = Math.abs(Math.sin(t * 3.25)); o.aimL = [0.2 + c * 0.9, 1.8, 1.2]; o.aimR = [-0.2 - c * 0.9, 1.8, 1.2]; o.hold = PLATE; o.holdL = PLATE; }
          else {
            o.ra = -1.4 - Math.max(0, beat) * 0.7; o.la = -0.8; o.hold = MALLET;
            pen.part(g, 'cyl', [0, 2.7, 1.9], [4.4, 2.0, 4.4], '#d8203a', { rx: Math.PI / 2 }); pen.part(g, 'cyl', [0, 2.7, 2.95], [4.0, 0.12, 4.0], '#fff6e2', { rx: Math.PI / 2 }); pen.part(g, 'box', [0, 2.7, 3.05], [2.2, 2.2, 0.06], '#ffd21f', { dec: 'totora_sun' });
          }
          if (L) person(pen, g, o);
        }
      };
      return me;
    });
    Rigs.register('totora_dancers', function (spec, ctx) {
      var n = spec.n || 5, me = { radius: 30, at: spec.p, kind: 'totora_dancers', party: -100 };
      me.event = function (kind) { if (kind === 'flag_capture') me.party = Rigs.clock(); };
      me.draw = function (pen, t) {
        var M = global.Mannequin;
        if (!M || pen.away(spec.p) > 260) return;
        for (var i = 0; i < n; i++) {
          var ring = t * 0.5 + i * TAU / n, r = 6.2 + Math.sin(t * 0.8) * 1.2, spin = Math.max(0, Math.sin(t * 0.8 + i * 0.5)), hot = t - me.party < 9 ? 1 : 0;
          me.a = me.a || []; me.a[i] = (me.a[i] || 0) + (0.02 + (spin + hot) * 0.12) * (me.t0 ? clamp((t - me.t0) * 60, 0, 4) : 1);
          var f = Rigs.frame([spec.p[0] + Math.cos(ring) * r, spec.p[1] + Math.abs(Math.sin(t * 6.5 + i)) * 0.16, spec.p[2] + Math.sin(ring) * r], me.a[i], 1), c = CLOTH[(i * 2) % 7];
          var o = M.merge(M.walk(t * 9 + i, 0.35), { la: -2.5 + Math.sin(t * 6.5) * 0.2, ra: 0.2, lx: 0.5, rx: 0.9 + spin * 0.4, t: t, hat: 'bowler', hatColour: '#241c1e', band: c, kit: [skirt(c, 0.25 + spin), { k: 'scarf', c: CLOTH[(i * 2 + 3) % 7] }] });
          var fr = person(pen, f, o);
          // a handkerchief, going round over everybody's heads
          if (fr) { var h = child(fr.hand.l, [0, 0.3, 0], 0, t * 9, 0); pen.part(h, 'box', [0, 0.1, 0.8], [0.9, 0.06, 1.3], '#ffffff', { rx: Math.sin(t * 9 + i) * 0.4 }); }
        }
        me.t0 = t;
      };
      return me;
    });

    /* A capture: the bird that has just got its own back throws everything
       it has into the air. */
    Rigs.register('totora_fireworks', function (spec, ctx) {
      var at = { red: spec.red_p, blue: spec.blue_p }, me = { radius: 1e6, at: spec.p, kind: 'totora_fireworks', on: -100, team: 'red' };
      me.event = function (kind, msg) {
        if (kind !== 'flag_capture' || !msg) return;
        me.on = Rigs.clock(); me.team = msg.team === 'blue' ? 'blue' : 'red';
        if (ctx.sound) { var p = at[me.team]; ctx.sound('br_totora_petard', p, 3); }
      };
      me.draw = function (pen, t) {
        var age = t - me.on;
        if (age < 0 || age > 9) return;
        var home = at[me.team] || spec.p, C = [TEAM_LIGHT[me.team], '#ffd21f', '#ffffff', TEAM[me.team], '#ff2f8f'], k, i;
        for (k = 0; k < 7; k++) {
          var u = (age - k * 0.75) / 2.6;
          if (u < 0 || u > 1) continue;
          var mid = k < 4, from = mid ? home : spec.p, ox = (hash(k * 3.7) - 0.5) * (mid ? 60 : 50), oz = (hash(k * 5.9) - 0.5) * (mid ? 90 : 50), top = 42 + hash(k * 2.3) * 24;
          if (u < 0.22) { pen.part(Rigs.frame([from[0] + ox * u / 0.22, lerp(from[1], top, u / 0.22), from[2] + oz * u / 0.22], 0, 1), 'box', [0, 0, 0], [0.7, 2.6, 0.7], '#fff0a0', { m: 'neon' }); continue; }
          var v = (u - 0.22) / 0.78, R = 17 * (1 - Math.pow(1 - v, 3));
          for (i = 0; i < 26; i++) {
            var a = i * 2.399, z = 1 - 2 * (i + 0.5) / 26, r = Math.sqrt(1 - z * z), s = 1.5 * (1 - v) + 0.25;
            pen.part(Rigs.frame([from[0] + ox + Math.cos(a) * r * R, top + z * R - v * v * 11, from[2] + oz + Math.sin(a) * r * R], a, 1), 'box', [0, 0, 0], [s, s, s], C[(i + k) % 5], { m: 'neon', a: 1 - v * v, rx: v * 5 });
          }
        }
        // and a snow of petals over the altar
        for (i = 0; i < 46; i++) {
          var w = frac(hash(i) + age * 0.13), x = home[0] + (hash(i * 3.1) - 0.5) * 60 + Math.sin(t + i) * 2, y = 58 - w * 40;
          pen.part(Rigs.frame([x, y, home[2] + (hash(i * 7.3) - 0.5) * 70], t * 2 + i, 1), 'box', [0, 0, 0], [0.9, 0.08, 0.6], C[i % 5], { rx: t * 3 + i, a: clamp(9 - age, 0, 1) });
        }
      };
      return me;
    });
  }

  // ==== arrival and picture ====
  // (plain ones for now: an island woven a reed at a time, and a boat on a lake)
  var Intro = global.AreaIntro;
  if (Intro && Intro.register) {
    Intro.register('br_totora', {
      tagline: 'Mind the frogs. They are only looking.',
      accent: '#ffc93c',
      cues: [[0.3, 'br_totora_reeds', 0.8], [1.6, 'br_totora_zampona', 0.8], [4.2, 'br_totora_roar', 0.5]],
      setup: function (r) {
        var reeds = [];
        for (var i = 0; i < 220; i++) reeds.push({ at: 0.2 + 3.4 * Math.sqrt(i / 220), y: 560 + r() * 250, x: 260 + r() * 820, w: 180 + r() * 300, c: ['#ffbd2e', '#ffd25c', '#e8981e', '#96c832'][i % 4] });
        return { reeds: reeds };
      },
      draw: function (ctx, t, d) {
        var g = ctx.createLinearGradient(0, 0, 0, 520);
        g.addColorStop(0, '#3472e2'); g.addColorStop(1, '#d2ecff');
        ctx.fillStyle = g; ctx.fillRect(0, 0, 1600, 520);
        ctx.fillStyle = '#f4f8ff';
        for (var i = 0; i < 7; i++) { ctx.beginPath(); ctx.moveTo(i * 260 - 160, 520); ctx.lineTo(i * 260 + 10, 250 + (i * 83) % 120); ctx.lineTo(i * 260 + 190, 520); ctx.fill(); }
        ctx.fillStyle = '#1559c8'; ctx.fillRect(0, 520, 1600, 380);
        d.reeds.forEach(function (q) {
          var k = Math.max(0, Math.min(1, (t - q.at) * 4));
          if (k > 0) { ctx.fillStyle = q.c; ctx.fillRect(q.x, q.y, q.w * k, 9); }
        });
      },
      title: function (ctx, t, d, run) {
        var k = Math.max(0, Math.min(1, (t - 3.4) * 2));
        if (!k) return;
        ctx.globalAlpha = k; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.font = 'bold 120px "Arial Black", Verdana, sans-serif';
        ctx.fillStyle = '#7a3a12'; ctx.fillText((run.info.name || 'Lago Totora').toUpperCase(), 805, 206);
        ctx.fillStyle = '#ffd25c'; ctx.fillText((run.info.name || 'Lago Totora').toUpperCase(), 800, 200);
        ctx.globalAlpha = 1;
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('br_totora', {
      camera: [[-34, 20, 40], [0, 5, 0], 46],
      sky: { top: '#3472e2', horizon: '#d2ecff', sun: [-0.28, 0.76, 0.52], clouds: 0.3, tint: '#fff4dc' },
      build: function (parts, k) {
        k.box([0, -0.6, 0], [400, 0.8, 400], '#1a84dc');
        [[30, 1.0, 22, '#96c832'], [26, 2.0, 18, '#e8981e'], [22, 3.0, 14, '#ffbd2e']].forEach(function (q) { k.box([0, q[1] - 0.5, 0], [q[0], 1, q[2]], q[3], { st: 1 }); });
        k.box([5, 6, 0], [9, 6, 8], '#ffd25c'); k.box([5, 9.7, 0], [11, 1.6, 10], '#c47f1e'); k.box([5, 11.2, 0], [11, 1.4, 6], '#e8981e');
        for (var i = -3; i <= 3; i++) k.box([-6, 9 - Math.abs(i) * 0.8, i * 2.4], [0.7, 12, 2], i % 2 ? '#f8f4e8' : '#ffbd2e', { r: [i * 0.24, 0, 0] });
        k.player(-6, 9, 2.4, { y: 3, anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
