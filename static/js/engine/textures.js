/* BLOCKHAVEN engine -- every texture in the project is drawn at runtime on a
   2D canvas, so the whole platform ships without a single image asset. */
(function (global) {
  'use strict';

  var CELL = 128;
  /* 16x16 cells -> a 2048x2048 atlas.  It was 10x10, which every decal
     painter (they are all prewarmed), every face, and a Last Light area's
     signage had to share -- and an overflowing atlas recycles cells, so the
     next thing painted lands on top of something still in use.  2048 is a
     power of two and inside every WebGL implementation's texture limit. */
  var GRID = 16;
  var SIZE = CELL * GRID;

  var Textures = {
    atlasCanvas: null,
    slots: {},                  // name -> {u, v, s}
    nextSlot: 1,                // slot 0 is a plain white square
    version: 0,
    changes: []                 // {v, x, y}: which cell each version painted
  };

  /* Re-sending the whole 2048x2048 atlas (16 MB, then its mipmaps) every time
     one cell is painted -- a face for somebody who just joined, the signage
     of the area a round moved to -- stalled a frame for every paint, and an
     area change paints dozens.  So every paint is logged by cell, and a
     renderer that is only a few versions behind sends just those cells
     (uploadAtlas).  The log is short; one that has fallen further behind
     than it reaches gets the whole atlas, as before. */
  var CHANGE_LOG = 256;
  var MAX_CELL_UPLOADS = 96;

  function painted(slot) {
    Textures.version++;
    Textures.changes.push({ v: Textures.version, x: slot.x, y: slot.y });
    if (Textures.changes.length > CHANGE_LOG) {
      Textures.changes.splice(0, Textures.changes.length - CHANGE_LOG);
    }
  }

  function ensureCanvas() {
    if (Textures.atlasCanvas) return Textures.atlasCanvas;
    var canvas = document.createElement('canvas');
    canvas.width = SIZE;
    canvas.height = SIZE;
    // painted a cell at a time and read back a cell at a time (uploadAtlas)
    var ctx = canvas.getContext('2d', { willReadFrequently: true });
    ctx.clearRect(0, 0, SIZE, SIZE);
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, CELL, CELL);
    Textures.atlasCanvas = canvas;
    Textures.ctx = ctx;
    return canvas;
  }

  function allocate(name) {
    if (Textures.slots[name]) return Textures.slots[name];
    // a cell given back (a sign from an area no longer being played) is
    // used again before the atlas grows into recycling live artwork
    var index = (Textures.freeCells && Textures.freeCells.length) ? Textures.freeCells.pop()
      : Textures.nextSlot++;
    // slot 0 is the plain white square every untextured part samples, so an
    // overflowing atlas recycles cells from 1 upwards rather than stamping
    // artwork over it.
    if (index >= GRID * GRID) index = 1 + ((index - 1) % (GRID * GRID - 1));
    var cx = (index % GRID), cy = Math.floor(index / GRID);
    var slot = { u: cx / GRID, v: cy / GRID, s: 1 / GRID, x: cx * CELL, y: cy * CELL,
                 index: index };
    Textures.slots[name] = slot;
    return slot;
  }

  function cellContext(slot, background) {
    ensureCanvas();
    var ctx = Textures.ctx;
    ctx.save();
    ctx.beginPath();
    ctx.rect(slot.x, slot.y, CELL, CELL);
    ctx.clip();
    ctx.clearRect(slot.x, slot.y, CELL, CELL);
    if (background) {
      ctx.fillStyle = background;
      ctx.fillRect(slot.x, slot.y, CELL, CELL);
    }
    ctx.translate(slot.x, slot.y);
    return ctx;
  }

  // --------------------------------------------------------------- faces
  Textures.drawFace = function (name, shapes) {
    var key = 'face:' + name;
    if (Textures.slots[key]) return Textures.slots[key];
    var slot = allocate(key);
    var ctx = cellContext(slot, null);
    var cx = CELL / 2, cy = CELL / 2, S = CELL;
    (shapes || []).forEach(function (shape) {
      ctx.save();
      ctx.fillStyle = shape.c || '#1a1a1a';
      ctx.strokeStyle = shape.c || '#1a1a1a';
      var x = cx + (shape.x || 0) * S;
      var y = cy + (shape.y || 0) * S;
      if (shape.k === 'ellipse') {
        ctx.beginPath();
        ctx.ellipse(x, y, (shape.w || 0.1) * S / 2, (shape.h || 0.1) * S / 2, 0, 0, Math.PI * 2);
        ctx.fill();
      } else if (shape.k === 'rect') {
        ctx.translate(x, y);
        if (shape.rot) ctx.rotate(shape.rot);
        ctx.fillRect(-(shape.w || 0.1) * S / 2, -(shape.h || 0.1) * S / 2,
                     (shape.w || 0.1) * S, (shape.h || 0.1) * S);
      } else if (shape.k === 'arc') {
        ctx.beginPath();
        ctx.lineWidth = (shape.w || 0.05) * S;
        ctx.lineCap = 'round';
        ctx.arc(x, y, (shape.r || 0.2) * S,
                (shape.a0 || 0) * Math.PI * 2, (shape.a1 || 1) * Math.PI * 2);
        ctx.stroke();
      } else if (shape.k === 'star') {
        // n points (5 by default); ``i`` is the inner radius as a fraction
        var n = shape.n || 5, inner = shape.i || (n === 4 ? 0.32 : 0.45);
        ctx.beginPath();
        for (var si = 0; si < n * 2; si++) {
          var sr = (si % 2 ? inner : 1) * (shape.r || 0.1) * S;
          var sa = (si / (n * 2)) * Math.PI * 2 - Math.PI / 2 + (shape.rot || 0);
          ctx[si ? 'lineTo' : 'moveTo'](x + Math.cos(sa) * sr, y + Math.sin(sa) * sr);
        }
        ctx.closePath(); ctx.fill();
      } else if (shape.k === 'poly') {
        ctx.beginPath();
        (shape.pts || []).forEach(function (q, qi) {
          ctx[qi ? 'lineTo' : 'moveTo'](cx + q[0] * S, cy + q[1] * S);
        });
        ctx.closePath(); ctx.fill();
      } else if (shape.k === 'line') {
        ctx.beginPath();
        ctx.lineWidth = (shape.w || 0.03) * S; ctx.lineCap = 'round';
        ctx.moveTo(cx + shape.x1 * S, cy + shape.y1 * S);
        ctx.lineTo(cx + shape.x2 * S, cy + shape.y2 * S);
        ctx.stroke();
      } else if (shape.k === 'ring') {
        ctx.beginPath();
        ctx.lineWidth = (shape.w || 0.02) * S;
        ctx.arc(x, y, (shape.r || 0.05) * S, 0, Math.PI * 2);
        ctx.stroke();
      } else if (shape.k === 'heart') {
        var hs = (shape.s || 0.1) * S;
        ctx.beginPath();
        ctx.moveTo(x, y + hs * 0.45);
        ctx.bezierCurveTo(x - hs * 0.9, y - hs * 0.15, x - hs * 0.45, y - hs * 0.75, x, y - hs * 0.3);
        ctx.bezierCurveTo(x + hs * 0.45, y - hs * 0.75, x + hs * 0.9, y - hs * 0.15, x, y + hs * 0.45);
        ctx.fill();
      }
      ctx.restore();
    });
    ctx.restore();
    painted(slot);
    return slot;
  };

  // -------------------------------------------------------------- decals
  var decalPainters = {};

  function painter(name, fn) { decalPainters[name] = fn; }

  painter('letter_R', function (ctx) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#c4281c';
    ctx.font = 'bold 104px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('R', CELL / 2, CELL / 2 + 4);
  });

  painter('skull', function (ctx) {
    ctx.fillStyle = '#1b1b1b'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#f2f3f3';
    ctx.beginPath(); ctx.ellipse(64, 54, 34, 30, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillRect(48, 76, 32, 18);
    ctx.fillStyle = '#1b1b1b';
    ctx.beginPath(); ctx.ellipse(52, 50, 9, 11, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(76, 50, 9, 11, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillRect(58, 66, 12, 10);
    ctx.fillStyle = '#f2f3f3';
    for (var i = 0; i < 3; i++) ctx.fillRect(50 + i * 12, 86, 8, 12);
  });

  function banner(colour, dark) {
    return function (ctx) {
      ctx.fillStyle = colour; ctx.fillRect(0, 0, CELL, CELL);
      ctx.fillStyle = dark;
      ctx.beginPath();
      ctx.moveTo(0, 0); ctx.lineTo(CELL, 0); ctx.lineTo(CELL, 96);
      ctx.lineTo(64, 120); ctx.lineTo(0, 96); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#f7e9c0';
      ctx.beginPath();
      ctx.moveTo(64, 24); ctx.lineTo(92, 46); ctx.lineTo(82, 84);
      ctx.lineTo(46, 84); ctx.lineTo(36, 46); ctx.closePath(); ctx.fill();
      ctx.fillStyle = colour;
      ctx.beginPath(); ctx.arc(64, 60, 15, 0, Math.PI * 2); ctx.fill();
    };
  }
  painter('banner_red', banner('#c4281c', '#8c1c15'));
  painter('banner_blue', banner('#0d69ac', '#0a3c69'));

  painter('burger', function (ctx) {
    ctx.clearRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#e0a94e';
    ctx.beginPath(); ctx.ellipse(64, 44, 46, 26, 0, Math.PI, 0); ctx.fill();
    ctx.fillStyle = '#f2e2b0';
    for (var i = 0; i < 7; i++) {
      ctx.beginPath();
      ctx.ellipse(30 + i * 11, 32 + (i % 2) * 5, 3, 2, 0, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = '#5aa84f'; ctx.fillRect(16, 52, 96, 9);
    ctx.fillStyle = '#7c4a2a'; ctx.fillRect(18, 61, 92, 16);
    ctx.fillStyle = '#f5c518'; ctx.fillRect(20, 77, 88, 8);
    ctx.fillStyle = '#e0a94e';
    ctx.beginPath(); ctx.ellipse(64, 88, 46, 18, 0, 0, Math.PI); ctx.fill();
  });

  painter('logo_block', function (ctx) {
    ctx.clearRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#f2f3f3'; ctx.fillRect(40, 40, 48, 48);
    ctx.fillStyle = '#b8b8b8'; ctx.fillRect(48, 48, 32, 32);
    ctx.fillStyle = '#8f9296'; ctx.fillRect(56, 56, 16, 16);
  });

  painter('tux', function (ctx) {
    ctx.clearRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#f2f3f3';
    ctx.beginPath(); ctx.moveTo(46, 0); ctx.lineTo(82, 0); ctx.lineTo(64, 40);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#1b2a35';
    ctx.beginPath(); ctx.moveTo(64, 34); ctx.lineTo(50, 46); ctx.lineTo(64, 54);
    ctx.lineTo(78, 46); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#c4281c';
    ctx.beginPath(); ctx.moveTo(52, 28); ctx.lineTo(76, 28); ctx.lineTo(64, 42);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#dcdcdc';
    ctx.fillRect(60, 60, 8, 8); ctx.fillRect(60, 84, 8, 8);
  });

  painter('chevron', function (ctx) {
    ctx.clearRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#e0c060'; ctx.lineWidth = 10;
    for (var i = 0; i < 3; i++) {
      ctx.beginPath();
      ctx.moveTo(30, 40 + i * 22); ctx.lineTo(64, 62 + i * 22); ctx.lineTo(98, 40 + i * 22);
      ctx.stroke();
    }
  });

  painter('flowers', function (ctx) {
    ctx.clearRect(0, 0, CELL, CELL);
    var colours = ['#ffd166', '#ef476f', '#06d6a0', '#f7f7f7'];
    for (var i = 0; i < 12; i++) {
      var x = 14 + (i * 37) % 104, y = 16 + ((i * 53) % 96);
      ctx.fillStyle = colours[i % colours.length];
      for (var k = 0; k < 5; k++) {
        var a = (k / 5) * Math.PI * 2;
        ctx.beginPath();
        ctx.ellipse(x + Math.cos(a) * 6, y + Math.sin(a) * 6, 4, 4, 0, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.fillStyle = '#ffe066';
      ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.fill();
    }
  });

  painter('sigil', function (ctx) {
    ctx.clearRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#c78bff'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(64, 64, 40, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath();
    for (var i = 0; i < 5; i++) {
      var a = -Math.PI / 2 + (i * 4 * Math.PI * 2) / 5;
      var x = 64 + Math.cos(a) * 36, y = 64 + Math.sin(a) * 36;
      if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    }
    ctx.closePath(); ctx.stroke();
  });

  painter('hazard', function (ctx) {
    ctx.fillStyle = '#f2b01e'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#1b1b1b';
    for (var i = -CELL; i < CELL * 2; i += 32) {
      ctx.beginPath();
      ctx.moveTo(i, 0); ctx.lineTo(i + 16, 0); ctx.lineTo(i + 16 - CELL, CELL);
      ctx.lineTo(i - CELL, CELL); ctx.closePath(); ctx.fill();
    }
  });

  function teamSign(label, colour) {
    return function (ctx) {
      ctx.fillStyle = '#f2f3f3'; ctx.fillRect(0, 0, CELL, CELL);
      ctx.fillStyle = colour; ctx.fillRect(0, 34, CELL, 60);
      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 34px Verdana, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(label, CELL / 2, 64);
      ctx.fillStyle = '#1b2a35';
      ctx.font = 'bold 14px Verdana, sans-serif';
      ctx.fillText('SPAWN', CELL / 2, 108);
    };
  }
  painter('sign_red', teamSign('RED', '#b8383b'));
  painter('sign_blue', teamSign('BLU', '#5885a2'));

  painter('sign_tycoon', function (ctx) {
    ctx.fillStyle = '#f2b01e'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#8c1c15';
    ctx.font = 'bold 22px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('PATTY', CELL / 2, 48);
    ctx.fillText('PLAINS', CELL / 2, 78);
  });

  /* ======================================================================
     WRAPPED PATTERNS
     These are printed over a whole surface rather than stuck on its front
     face (the part asks for it with ``wrap``), so a cone, a can or a cap
     carries the pattern all the way round.  Two rules follow from that.

     They are painted on transparency, not on a background: the shader mixes
     them over the part's own colour, so one "knit" pattern serves a blue
     beanie and a red one, and an item keeps being described by its colours.

     And they tile horizontally.  A mesh's U runs 0..1 once around, so
     anything crossing the edge has to be drawn again on the other side or
     there is a visible seam down the back of the hat -- which is what
     ``around`` does.
     ====================================================================== */

  /* Repeat a drawing at x and at x +/- CELL, so it survives the wrap. */
  function around(ctx, x, y, draw) {
    for (var k = -1; k <= 1; k++) {
      ctx.save();
      ctx.translate(x + k * CELL, y);
      draw(ctx);
      ctx.restore();
    }
  }

  function star(ctx, r, points) {
    ctx.beginPath();
    for (var i = 0; i < points * 2; i++) {
      var rad = i % 2 ? r * 0.45 : r;
      var a = (i / (points * 2)) * Math.PI * 2 - Math.PI / 2;
      ctx[i ? 'lineTo' : 'moveTo'](Math.cos(a) * rad, Math.sin(a) * rad);
    }
    ctx.closePath(); ctx.fill();
  }

  /* A deterministic scatter: the same hat comes out the same every time,
     which matters because these are baked once into the atlas. */
  function scatter(seed) {
    var s = seed;
    return function () { s = (s * 1103515245 + 12345) & 0x7fffffff; return s / 0x7fffffff; };
  }

  // the birthday cone: stars, spots and confetti printed over its colour
  painter('party', function (ctx) {
    var rnd = scatter(7);
    var colours = ['#f5c518', '#3c6fd6', '#2fa84f', '#f2f3f3', '#7a3fd6'];
    for (var i = 0; i < 26; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, c = colours[i % colours.length];
      ctx.fillStyle = c;
      if (i % 3 === 0) {
        around(ctx, x, y, function (g) { g.fillStyle = c; star(g, 9 + rnd() * 4, 5); });
      } else if (i % 3 === 1) {
        around(ctx, x, y, function (g) {
          g.fillStyle = c; g.beginPath(); g.arc(0, 0, 6 + rnd() * 3, 0, Math.PI * 2); g.fill();
        });
      } else {
        around(ctx, x, y, function (g) {
          g.fillStyle = c; g.rotate(rnd() * Math.PI); g.fillRect(-5, -2, 10, 4);
        });
      }
    }
  });

  // knitwear: two rows of interlocking Vs, the stitch a beanie is made of
  painter('knit', function (ctx) {
    ctx.lineCap = 'round';
    for (var row = 0; row < 8; row++) {
      var y = row * 16 + 8;
      ctx.strokeStyle = row % 2 ? 'rgba(0,0,0,0.20)' : 'rgba(255,255,255,0.20)';
      ctx.lineWidth = 4;
      for (var col = -1; col < 9; col++) {
        var x = col * 16 + (row % 2 ? 8 : 0);
        ctx.beginPath();
        ctx.moveTo(x, y - 6); ctx.lineTo(x + 8, y + 5); ctx.lineTo(x + 16, y - 6);
        ctx.stroke();
      }
    }
  });

  // a woven canvas/cloth weave, for caps and bucket hats
  painter('canvas', function (ctx) {
    for (var i = 0; i < CELL; i += 6) {
      ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.fillRect(i, 0, 3, CELL);
      ctx.fillStyle = 'rgba(0,0,0,0.10)'; ctx.fillRect(0, i, CELL, 3);
    }
  });

  // brushed felt, for a hat that should not look like plastic
  painter('felt', function (ctx) {
    var rnd = scatter(19);
    for (var i = 0; i < 900; i++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(255,255,255,0.07)' : 'rgba(0,0,0,0.09)';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 3, 1);
    }
  });

  // fur: strands lying over each other, light on top and dark beneath
  painter('fur', function (ctx) {
    var rnd = scatter(31);
    ctx.lineCap = 'round';
    for (var i = 0; i < 260; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, len = 6 + rnd() * 8;
      var lean = (rnd() - 0.5) * 6;
      ctx.strokeStyle = rnd() > 0.45 ? 'rgba(0,0,0,0.30)' : 'rgba(255,255,255,0.14)';
      ctx.lineWidth = 1 + rnd() * 1.6;
      around(ctx, x, y, function (g) {
        g.beginPath(); g.moveTo(0, 0); g.lineTo(lean, len); g.stroke();
      });
    }
  });

  // snow: flakes and specks over whatever the cap is dyed
  painter('snowflakes', function (ctx) {
    var rnd = scatter(5);
    ctx.strokeStyle = '#ffffff'; ctx.fillStyle = '#ffffff';
    for (var i = 0; i < 9; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 6 + rnd() * 6;
      around(ctx, x, y, function (g) {
        g.strokeStyle = '#ffffff'; g.lineWidth = 2; g.lineCap = 'round';
        for (var a = 0; a < 3; a++) {
          var ang = (a / 3) * Math.PI;
          g.beginPath();
          g.moveTo(-Math.cos(ang) * r, -Math.sin(ang) * r);
          g.lineTo(Math.cos(ang) * r, Math.sin(ang) * r);
          g.stroke();
        }
      });
    }
    for (i = 0; i < 40; i++) {
      ctx.globalAlpha = 0.8;
      ctx.beginPath(); ctx.arc(rnd() * CELL, rnd() * CELL, 1.5, 0, Math.PI * 2); ctx.fill();
    }
    ctx.globalAlpha = 1;
  });

  // candy cane: diagonal bands, drawn past both edges so the wrap is clean
  painter('candy', function (ctx) {
    ctx.fillStyle = '#f2f3f3';
    ctx.save();
    ctx.translate(CELL / 2, CELL / 2); ctx.rotate(-0.5); ctx.translate(-CELL / 2, -CELL / 2);
    for (var i = -CELL; i < CELL * 2; i += 32) ctx.fillRect(i, -CELL, 16, CELL * 3);
    ctx.restore();
  });

  // four-colour disruptive camouflage
  painter('camo', function (ctx) {
    var rnd = scatter(11);
    var tones = ['rgba(28,40,22,0.85)', 'rgba(96,104,62,0.85)',
                 'rgba(60,74,42,0.9)', 'rgba(128,124,86,0.7)'];
    ctx.fillStyle = tones[2]; ctx.fillRect(0, 0, CELL, CELL);
    for (var i = 0; i < 40; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 8 + rnd() * 16;
      var c = tones[i % tones.length];
      around(ctx, x, y, function (g) {
        g.fillStyle = c;
        g.beginPath();
        for (var k = 0; k < 7; k++) {
          var a = (k / 7) * Math.PI * 2;
          var rr = r * (0.6 + ((k * 37) % 11) / 18);
          g[k ? 'lineTo' : 'moveTo'](Math.cos(a) * rr, Math.sin(a) * rr);
        }
        g.closePath(); g.fill();
      });
    }
  });

  // denim: a twill weave with a lighter wear down the middle
  painter('denim', function (ctx) {
    var rnd = scatter(23);
    for (var i = -CELL; i < CELL; i += 4) {
      ctx.strokeStyle = 'rgba(255,255,255,0.09)'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(i, 0); ctx.lineTo(i + CELL, CELL); ctx.stroke();
      ctx.strokeStyle = 'rgba(0,0,0,0.10)';
      ctx.beginPath(); ctx.moveTo(i + 2, 0); ctx.lineTo(i + 2 + CELL, CELL); ctx.stroke();
    }
    for (var k = 0; k < 120; k++) {
      ctx.fillStyle = 'rgba(255,255,255,0.05)';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 2, 2);
    }
  });

  // hi-vis: two reflective bands round the garment
  painter('hivis', function (ctx) {
    ['rgba(240,244,248,0.92)', 'rgba(150,160,170,0.55)'].forEach(function (c, i) {
      ctx.fillStyle = c;
      ctx.fillRect(0, 34 + i * 6, CELL, i ? 4 : 14);
      ctx.fillRect(0, 78 + i * 6, CELL, i ? 4 : 14);
    });
  });

  // a carved lantern face, for the pumpkin hat
  painter('lantern', function (ctx) {
    ctx.fillStyle = '#2a1206';
    ctx.beginPath();
    ctx.moveTo(38, 44); ctx.lineTo(54, 44); ctx.lineTo(46, 62); ctx.closePath(); ctx.fill();
    ctx.beginPath();
    ctx.moveTo(90, 44); ctx.lineTo(74, 44); ctx.lineTo(82, 62); ctx.closePath(); ctx.fill();
    ctx.beginPath();
    ctx.moveTo(64, 62); ctx.lineTo(56, 74); ctx.lineTo(72, 74); ctx.closePath(); ctx.fill();
    ctx.beginPath();
    ctx.moveTo(30, 86); ctx.lineTo(98, 86); ctx.lineTo(90, 104); ctx.lineTo(38, 104);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#f2b01e';
    for (var i = 0; i < 4; i++) ctx.fillRect(40 + i * 16, 86, 8, 10);
  });

  // leather grain, for a belt or a strap
  painter('leather', function (ctx) {
    var rnd = scatter(41);
    for (var i = 0; i < 400; i++) {
      var x = rnd() * CELL, y = rnd() * CELL;
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.16)' : 'rgba(255,255,255,0.08)';
      ctx.beginPath(); ctx.arc(x, y, 1 + rnd() * 2, 0, Math.PI * 2); ctx.fill();
    }
    ctx.strokeStyle = 'rgba(0,0,0,0.25)';
    ctx.setLineDash([6, 5]); ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(0, 16); ctx.lineTo(CELL, 16); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, CELL - 16); ctx.lineTo(CELL, CELL - 16); ctx.stroke();
    ctx.setLineDash([]);
  });

  // plates and rivets, for armour and anything mechanical
  painter('rivets', function (ctx) {
    ctx.strokeStyle = 'rgba(0,0,0,0.35)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(0, CELL / 2); ctx.lineTo(CELL, CELL / 2); ctx.stroke();
    for (var i = 0; i < 8; i++) {
      var x = i * 16 + 8;
      [30, 98].forEach(function (y) {
        ctx.fillStyle = 'rgba(255,255,255,0.35)';
        ctx.beginPath(); ctx.arc(x, y, 4, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = 'rgba(0,0,0,0.30)';
        ctx.beginPath(); ctx.arc(x + 1, y + 1, 2.4, 0, Math.PI * 2); ctx.fill();
      });
    }
  });

  // a drink can's label: a band, a bubble and room for the colour underneath
  painter('cola', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.45)';
    ctx.fillRect(0, 40, CELL, 48);
    ctx.fillStyle = '#f2f3f3';
    ctx.font = 'bold 26px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('BLOXY', CELL / 2, 64);
    ctx.fillStyle = 'rgba(255,255,255,0.55)';
    for (var i = 0; i < 12; i++) {
      ctx.beginPath();
      ctx.arc(10 + (i * 37) % CELL, 14 + (i * 23) % 14, 2 + (i % 3), 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = 'rgba(255,255,255,0.22)';
    ctx.fillRect(0, 96, CELL, 6);
  });

  // stitched panels, for a sports cap
  painter('panels', function (ctx) {
    ctx.strokeStyle = 'rgba(0,0,0,0.28)'; ctx.lineWidth = 2;
    ctx.setLineDash([5, 4]);
    for (var i = 0; i < 6; i++) {
      var x = i * (CELL / 6);
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, CELL); ctx.stroke();
    }
    ctx.setLineDash([]);
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.fillRect(0, 0, CELL, 10);
  });

  // ------------------------------------------------ crate-era cosmetics
  // paisley teardrops on a bandana: white and dark on transparent, so one
  // print serves a red bandana and a blue one
  painter('paisley', function (ctx) {
    var rnd = scatter(13);
    for (var i = 0; i < 11; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 5 + rnd() * 4, a = rnd() * Math.PI * 2;
      around(ctx, x, y, function (g) {
        g.rotate(a);
        g.fillStyle = 'rgba(255,255,255,0.55)';
        g.beginPath();
        g.arc(0, 0, r, Math.PI * 0.5, Math.PI * 2.0);
        g.quadraticCurveTo(r * 0.2, r * 1.9, -r * 0.9, r * 2.2);
        g.quadraticCurveTo(0, r * 1.2, 0, r);
        g.fill();
        g.fillStyle = 'rgba(0,0,0,0.35)';
        g.beginPath(); g.arc(0, 0, r * 0.45, 0, Math.PI * 2); g.fill();
      });
    }
    ctx.fillStyle = 'rgba(255,255,255,0.7)';
    for (i = 0; i < 40; i++) {
      ctx.beginPath(); ctx.arc(rnd() * CELL, rnd() * CELL, 1.4, 0, Math.PI * 2); ctx.fill();
    }
  });

  // tiles: a chequer of polished floor tiles over the part's own colour,
  // with a veined light tile, a darker one and the grout between them
  painter('tiles', function (ctx) {
    var rnd = scatter(83), n = 4, s = CELL / n;
    for (var r = 0; r < n; r++) {
      for (var c = 0; c < n; c++) {
        ctx.fillStyle = (r + c) % 2 ? 'rgba(0,0,0,0.20)' : 'rgba(255,255,255,0.10)';
        ctx.fillRect(c * s, r * s, s, s);
        ctx.strokeStyle = (r + c) % 2 ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(c * s + rnd() * s, r * s);
        ctx.quadraticCurveTo(c * s + rnd() * s, r * s + s / 2, c * s + rnd() * s, r * s + s);
        ctx.stroke();
      }
    }
    ctx.fillStyle = 'rgba(40,32,24,0.38)';
    for (var k = 0; k < n; k++) {
      ctx.fillRect(k * s, 0, 1.5, CELL);
      ctx.fillRect(0, k * s, CELL, 1.5);
    }
  });

  // planks: a crate's boards, grain, gaps and nail heads
  painter('planks', function (ctx) {
    var rnd = scatter(29);
    for (var b = 0; b < 4; b++) {
      var y = b * 32;
      ctx.fillStyle = b % 2 ? 'rgba(0,0,0,0.10)' : 'rgba(255,255,255,0.06)';
      ctx.fillRect(0, y, CELL, 32);
      ctx.strokeStyle = 'rgba(0,0,0,0.16)'; ctx.lineWidth = 1;
      for (var g = 0; g < 5; g++) {
        var gy = y + 4 + rnd() * 24;
        ctx.beginPath(); ctx.moveTo(0, gy);
        ctx.bezierCurveTo(40, gy + rnd() * 6 - 3, 90, gy + rnd() * 6 - 3, CELL, gy);
        ctx.stroke();
      }
      ctx.fillStyle = 'rgba(0,0,0,0.42)';
      ctx.fillRect(0, y + 30, CELL, 2);
      ctx.fillStyle = 'rgba(30,24,18,0.7)';
      [10, CELL - 12].forEach(function (nx) {
        ctx.beginPath(); ctx.arc(nx, y + 16, 2.4, 0, Math.PI * 2); ctx.fill();
      });
    }
  });

  // a brass escutcheon with a keyhole, for a crate's lock plate
  painter('keyhole', function (ctx) {
    var g = ctx.createRadialGradient(54, 50, 6, 64, 64, 66);
    g.addColorStop(0, '#fff3b0'); g.addColorStop(0.5, '#e0b23a'); g.addColorStop(1, '#8a6410');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = 'rgba(70,46,6,0.7)'; ctx.lineWidth = 5;
    ctx.strokeRect(6, 6, CELL - 12, CELL - 12);
    ctx.fillStyle = '#1b130a';
    ctx.beginPath(); ctx.arc(64, 50, 15, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(56, 56); ctx.lineTo(72, 56); ctx.lineTo(77, 98); ctx.lineTo(51, 98);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.55)';
    [[18, 18], [110, 18], [18, 110], [110, 110]].forEach(function (q) {
      ctx.beginPath(); ctx.arc(q[0], q[1], 5, 0, Math.PI * 2); ctx.fill();
    });
  });

  // the ace of hearts, tucked into a top hat's band
  painter('card_ace', function (ctx) {
    ctx.fillStyle = '#fbfaf5'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#c9c2b0'; ctx.lineWidth = 4; ctx.strokeRect(4, 4, CELL - 8, CELL - 8);
    ctx.fillStyle = '#c4281c';
    ctx.font = 'bold 30px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('A', 22, 24); ctx.fillText('A', CELL - 22, CELL - 24);
    ctx.beginPath();
    ctx.moveTo(64, 92);
    ctx.bezierCurveTo(30, 68, 36, 38, 64, 52);
    ctx.bezierCurveTo(92, 38, 98, 68, 64, 92);
    ctx.fill();
  });

  // linen bandages: overlapping strips of old cloth, stained at the edges
  painter('linen', function (ctx) {
    var rnd = scatter(37);
    for (var i = 0; i < 9; i++) {
      var y = i * 15 - 4;
      ctx.save();
      ctx.translate(0, y); ctx.rotate((rnd() - 0.5) * 0.12);
      ctx.fillStyle = i % 2 ? 'rgba(255,255,255,0.10)' : 'rgba(0,0,0,0.08)';
      ctx.fillRect(-10, 0, CELL + 20, 15);
      ctx.fillStyle = 'rgba(80,60,30,0.28)';
      ctx.fillRect(-10, 13, CELL + 20, 2);
      ctx.restore();
    }
    for (i = 0; i < 300; i++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(90,70,40,0.10)' : 'rgba(255,255,255,0.10)';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 2, 1);
    }
  });

  // rosebuds on china, for the teacup
  painter('rosebuds', function (ctx) {
    var rnd = scatter(43);
    for (var i = 0; i < 8; i++) {
      var x = (i % 4) * 32 + 16 + (i > 3 ? 16 : 0), y = i > 3 ? 92 : 38;
      around(ctx, x, y, function (g) {
        g.fillStyle = '#3f8a4a';
        g.beginPath(); g.ellipse(-9, 6, 7, 3, -0.6, 0, Math.PI * 2); g.fill();
        g.beginPath(); g.ellipse(9, 6, 7, 3, 0.6, 0, Math.PI * 2); g.fill();
        g.fillStyle = '#e46a8a';
        g.beginPath(); g.arc(0, 0, 7.5, 0, Math.PI * 2); g.fill();
        g.strokeStyle = '#b8385e'; g.lineWidth = 1.6;
        g.beginPath(); g.arc(0, 0, 4, 0.5, 5.2); g.stroke();
      });
    }
    ctx.fillStyle = 'rgba(214,170,60,0.9)';
    ctx.fillRect(0, 2, CELL, 5); ctx.fillRect(0, CELL - 7, CELL, 5);
  });

  // hair: strands running from the crown down, light and dark, on
  // transparency so it suits any colour of hair
  painter('strands', function (ctx) {
    var rnd = scatter(53);
    ctx.lineCap = 'round';
    for (var i = 0; i < 70; i++) {
      var x = rnd() * CELL, w = 1 + rnd() * 2.2;
      var bend = (rnd() - 0.5) * 10;
      ctx.strokeStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.22)' : 'rgba(255,255,255,0.16)';
      ctx.lineWidth = w;
      [x, x - CELL, x + CELL].forEach(function (xx) {
        ctx.beginPath(); ctx.moveTo(xx, -4);
        ctx.quadraticCurveTo(xx + bend, CELL / 2, xx + bend * 0.4, CELL + 4);
        ctx.stroke();
      });
    }
  });

  // the stencil on a Blockhaven crate
  painter('crate_logo', function (ctx) {
    ctx.fillStyle = 'rgba(25,18,10,0.78)';
    ctx.font = 'bold 44px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('BH', 64, 52);
    ctx.font = 'bold 15px Verdana, sans-serif';
    ctx.fillText('HAT CRATE', 64, 88);
    ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(25,18,10,0.7)';
    ctx.strokeRect(10, 18, 108, 92);
  });

  // ...and on a Hallowed Harvest crate
  painter('crate_hallowed', function (ctx) {
    ctx.fillStyle = 'rgba(255,140,30,0.92)';
    ctx.font = 'bold 22px Georgia, serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('HALLOWED', 64, 30);
    ctx.fillText('HARVEST', 64, 98);
    ctx.save(); ctx.translate(64, 64);
    ctx.fillStyle = 'rgba(255,140,30,0.92)';
    ctx.beginPath(); ctx.ellipse(0, 2, 22, 17, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = 'rgba(20,10,4,0.9)';
    ctx.beginPath(); ctx.moveTo(-12, -2); ctx.lineTo(-4, -2); ctx.lineTo(-8, -10); ctx.fill();
    ctx.beginPath(); ctx.moveTo(12, -2); ctx.lineTo(4, -2); ctx.lineTo(8, -10); ctx.fill();
    ctx.fillRect(-12, 6, 24, 5);
    ctx.restore();
  });

  // stitched seams, for leather masks and patches
  painter('stitches', function (ctx) {
    ctx.strokeStyle = 'rgba(40,24,10,0.55)'; ctx.lineWidth = 3; ctx.lineCap = 'round';
    for (var row = 0; row < 3; row++) {
      var y = 24 + row * 40;
      for (var x = 6; x < CELL; x += 14) {
        ctx.beginPath(); ctx.moveTo(x, y - 4); ctx.lineTo(x + 6, y + 4); ctx.stroke();
      }
    }
  });

  // a full moon over a bat, for the event's banners and badges
  painter('moonbat', function (ctx) {
    var g = ctx.createRadialGradient(64, 64, 10, 64, 64, 60);
    g.addColorStop(0, '#fff6c8'); g.addColorStop(0.7, '#ffcf5a'); g.addColorStop(1, '#e08a1a');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(64, 64, 58, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#1a1024';
    ctx.beginPath();
    ctx.moveTo(64, 56);
    [[78, 46], [96, 50], [108, 66], [94, 62], [86, 72], [76, 64], [64, 80], [52, 64],
     [42, 72], [34, 62], [20, 66], [32, 50], [50, 46]].forEach(function (q) { ctx.lineTo(q[0], q[1]); });
    ctx.closePath(); ctx.fill();
  });

  /* ------------------------------------------------------- badge emblems
     The pictures struck on the face of a badge (app/models/badges.py names
     them).  They are stickers -- transparent round the picture -- drawn in a
     cream with a dark keyline so they read on any enamel and at the size of
     a badge worn on a chest.  ``Textures.paintEmblem`` draws one straight
     onto any 2D canvas, which is how the in-game toast shows it. */
  var INK = 'rgba(16,10,4,0.82)', CREAM = '#fff4d6';

  function inked(ctx, path, fill, width) {
    ctx.save();
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ctx.beginPath(); path(ctx);
    ctx.lineWidth = width || 8; ctx.strokeStyle = INK; ctx.stroke();
    ctx.fillStyle = fill; ctx.fill();
    ctx.restore();
  }
  function stroked(ctx, path, colour, width) {
    ctx.save();
    ctx.lineJoin = 'round'; ctx.lineCap = 'round';
    ctx.beginPath(); path(ctx);
    ctx.lineWidth = (width || 6) + 6; ctx.strokeStyle = INK; ctx.stroke();
    ctx.lineWidth = width || 6; ctx.strokeStyle = colour; ctx.stroke();
    ctx.restore();
  }
  function poly(points) {
    return function (g) {
      g.moveTo(points[0][0], points[0][1]);
      for (var i = 1; i < points.length; i++) g.lineTo(points[i][0], points[i][1]);
      g.closePath();
    };
  }
  function circlePath(x, y, r) { return function (g) { g.arc(x, y, r, 0, Math.PI * 2); }; }

  var emblems = {};
  function emblem(name, fn) { emblems[name] = fn; painter(name, fn); }

  emblem('em_flag', function (ctx) {
    stroked(ctx, function (g) { g.moveTo(38, 108); g.lineTo(38, 18); }, CREAM, 7);
    inked(ctx, function (g) {
      g.moveTo(42, 22); g.bezierCurveTo(62, 12, 78, 34, 104, 24);
      g.lineTo(100, 62); g.bezierCurveTo(76, 72, 60, 50, 42, 60); g.closePath();
    }, '#ff5a3c');
    inked(ctx, poly([[74, 28], [62, 46], [70, 46], [64, 60], [80, 40], [72, 40], [78, 28]]), '#ffd24a', 4);
    inked(ctx, function (g) { g.rect(26, 104, 26, 10); }, CREAM, 5);
  });

  emblem('em_return', function (ctx) {
    stroked(ctx, function (g) { g.arc(64, 66, 42, -0.25 * Math.PI, 1.25 * Math.PI); }, '#7fd1ff', 8);
    inked(ctx, poly([[96, 26], [108, 52], [80, 50]]), '#7fd1ff', 6);
    stroked(ctx, function (g) { g.moveTo(54, 92); g.lineTo(54, 40); }, CREAM, 5);
    inked(ctx, poly([[57, 42], [84, 48], [57, 62]]), '#ff5a3c', 6);
  });

  emblem('em_crosshair', function (ctx) {
    stroked(ctx, circlePath(64, 64, 40), '#ff5a3c', 7);
    stroked(ctx, circlePath(64, 64, 20), CREAM, 5);
    [[64, 8, 64, 34], [64, 94, 64, 120], [8, 64, 34, 64], [94, 64, 120, 64]].forEach(function (l) {
      stroked(ctx, function (g) { g.moveTo(l[0], l[1]); g.lineTo(l[2], l[3]); }, CREAM, 6);
    });
    inked(ctx, circlePath(64, 64, 6), '#ff5a3c', 4);
  });

  emblem('em_bolt', function (ctx) {
    inked(ctx, poly([[76, 8], [34, 70], [60, 70], [48, 120], [96, 50], [68, 50], [86, 8]]), '#ffd24a', 9);
    ctx.fillStyle = 'rgba(255,255,255,0.65)';
    ctx.beginPath(); ctx.moveTo(74, 16); ctx.lineTo(48, 62); ctx.lineTo(56, 62); ctx.lineTo(80, 16); ctx.fill();
  });

  emblem('em_trophy', function (ctx) {
    stroked(ctx, function (g) { g.arc(30, 44, 14, 0.5 * Math.PI, 1.6 * Math.PI); }, '#ffd24a', 6);
    stroked(ctx, function (g) { g.arc(98, 44, 14, 1.4 * Math.PI, 0.5 * Math.PI); }, '#ffd24a', 6);
    inked(ctx, function (g) {
      g.moveTo(32, 22); g.lineTo(96, 22); g.bezierCurveTo(96, 62, 84, 78, 64, 80);
      g.bezierCurveTo(44, 78, 32, 62, 32, 22); g.closePath();
    }, '#ffd24a');
    inked(ctx, function (g) { g.rect(56, 78, 16, 18); }, '#e2a10e', 6);
    inked(ctx, function (g) { g.rect(38, 96, 52, 14); }, CREAM, 7);
    inked(ctx, function (g) {
      for (var i = 0; i < 10; i++) {
        var rad = i % 2 ? 6 : 14, a = i * Math.PI / 5 - Math.PI / 2;
        g[i ? 'lineTo' : 'moveTo'](64 + Math.cos(a) * rad, 46 + Math.sin(a) * rad);
      }
      g.closePath();
    }, CREAM, 4);
  });

  emblem('em_tower', function (ctx) {
    inked(ctx, poly([[30, 112], [30, 34], [40, 34], [40, 22], [52, 22], [52, 34], [58, 34],
                     [58, 22], [70, 22], [70, 34], [76, 34], [76, 22], [88, 22], [88, 34],
                     [98, 34], [98, 112]]), CREAM);
    inked(ctx, function (g) { g.moveTo(52, 112); g.lineTo(52, 84); g.arc(64, 84, 12, Math.PI, 0); g.lineTo(76, 112); }, '#3b4a5c', 5);
    inked(ctx, function (g) { g.rect(58, 48, 12, 16); }, '#7fd1ff', 4);
  });

  emblem('em_clock', function (ctx) {
    inked(ctx, circlePath(64, 66, 44), CREAM);
    for (var i = 0; i < 12; i++) {
      var a = i * Math.PI / 6;
      ctx.fillStyle = INK;
      ctx.beginPath(); ctx.arc(64 + Math.sin(a) * 35, 66 - Math.cos(a) * 35, i % 3 ? 2.5 : 4.5, 0, Math.PI * 2); ctx.fill();
    }
    stroked(ctx, function (g) { g.moveTo(64, 66); g.lineTo(60, 36); }, '#1b2a35', 5);
    stroked(ctx, function (g) { g.moveTo(64, 66); g.lineTo(86, 72); }, '#ff5a3c', 4);
    inked(ctx, function (g) { g.rect(56, 10, 16, 10); }, '#ffd24a', 4);
  });

  emblem('em_hourglass', function (ctx) {
    inked(ctx, function (g) { g.rect(28, 12, 72, 12); }, '#8a5226', 6);
    inked(ctx, function (g) { g.rect(28, 104, 72, 12); }, '#8a5226', 6);
    inked(ctx, poly([[36, 24], [92, 24], [66, 64], [92, 104], [36, 104], [62, 64]]), 'rgba(220,240,255,0.95)', 7);
    inked(ctx, poly([[46, 38], [82, 38], [64, 60]]), '#ffb03a', 3);
    inked(ctx, poly([[42, 102], [86, 102], [64, 80]]), '#ffb03a', 3);
  });

  emblem('em_sunrise', function (ctx) {
    for (var i = 0; i < 9; i++) {
      var a = Math.PI + (i + 0.5) * Math.PI / 9;
      stroked(ctx, (function (a) { return function (g) {
        g.moveTo(64 + Math.cos(a) * 36, 80 + Math.sin(a) * 36);
        g.lineTo(64 + Math.cos(a) * 56, 80 + Math.sin(a) * 56); }; })(a), '#ffd24a', 5);
    }
    inked(ctx, function (g) { g.arc(64, 80, 30, Math.PI, 0); g.closePath(); }, '#ff8c1a');
    stroked(ctx, function (g) { g.moveTo(10, 84); g.lineTo(118, 84); }, CREAM, 6);
    stroked(ctx, function (g) { g.moveTo(30, 100); g.lineTo(98, 100); }, CREAM, 5);
  });

  emblem('em_cross', function (ctx) {
    inked(ctx, circlePath(64, 64, 50), CREAM);
    inked(ctx, poly([[50, 22], [78, 22], [78, 50], [106, 50], [106, 78], [78, 78], [78, 106],
                     [50, 106], [50, 78], [22, 78], [22, 50], [50, 50]]), '#e8312a', 6);
  });

  emblem('em_hand', function (ctx) {
    inked(ctx, function (g) {
      g.moveTo(40, 112); g.lineTo(44, 70); g.lineTo(34, 52); g.lineTo(40, 48); g.lineTo(50, 60);
      g.lineTo(48, 26); g.lineTo(56, 24); g.lineTo(60, 54); g.lineTo(62, 16); g.lineTo(70, 16);
      g.lineTo(70, 54); g.lineTo(76, 22); g.lineTo(84, 24); g.lineTo(80, 58); g.lineTo(90, 36);
      g.lineTo(97, 40); g.lineTo(86, 76); g.lineTo(84, 112); g.closePath();
    }, '#8fcf5a');
    ctx.strokeStyle = 'rgba(40,70,20,0.7)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(52, 84); ctx.lineTo(72, 92); ctx.stroke();
    inked(ctx, function (g) { g.rect(14, 104, 100, 12); }, '#6b4a2a', 6);
  });

  emblem('em_skull', function (ctx) {
    inked(ctx, function (g) {
      g.moveTo(30, 64); g.bezierCurveTo(26, 18, 102, 18, 98, 64);
      g.lineTo(90, 78); g.lineTo(88, 104); g.lineTo(40, 104); g.lineTo(38, 78); g.closePath();
    }, CREAM);
    ctx.fillStyle = '#1b130a';
    ctx.beginPath(); ctx.ellipse(48, 62, 11, 13, 0.2, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(80, 62, 11, 13, -0.2, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(64, 74); ctx.lineTo(58, 86); ctx.lineTo(70, 86); ctx.fill();
    for (var x = 48; x <= 80; x += 8) ctx.fillRect(x - 1.5, 92, 3, 12);
    ctx.fillStyle = '#ff4d3a';
    ctx.beginPath(); ctx.arc(48, 62, 4, 0, Math.PI * 2); ctx.arc(80, 62, 4, 0, Math.PI * 2); ctx.fill();
  });

  emblem('em_fist', function (ctx) {
    inked(ctx, function (g) {
      g.moveTo(30, 54); g.quadraticCurveTo(30, 30, 50, 32); g.lineTo(92, 32);
      g.quadraticCurveTo(104, 34, 104, 50); g.lineTo(104, 76); g.quadraticCurveTo(100, 96, 80, 98);
      g.lineTo(80, 118); g.lineTo(42, 118); g.lineTo(42, 96); g.quadraticCurveTo(30, 88, 30, 72); g.closePath();
    }, '#ffb46b');
    ctx.strokeStyle = INK; ctx.lineWidth = 4;
    [52, 70, 88].forEach(function (x) { ctx.beginPath(); ctx.moveTo(x, 33); ctx.lineTo(x, 56); ctx.stroke(); });
    ctx.beginPath(); ctx.moveTo(32, 58); ctx.quadraticCurveTo(60, 54, 70, 72); ctx.stroke();
    ctx.strokeStyle = '#ff5a3c'; ctx.lineWidth = 5;
    [[18, 30, 8, 22], [16, 50, 4, 50], [22, 70, 10, 78]].forEach(function (l) {
      ctx.beginPath(); ctx.moveTo(l[0], l[1]); ctx.lineTo(l[2], l[3]); ctx.stroke();
    });
  });

  emblem('em_bomb', function (ctx) {
    inked(ctx, circlePath(58, 74, 38), '#2b2f36');
    ctx.fillStyle = 'rgba(255,255,255,0.35)';
    ctx.beginPath(); ctx.ellipse(46, 60, 10, 6, -0.7, 0, Math.PI * 2); ctx.fill();
    inked(ctx, function (g) { g.rect(74, 30, 16, 14); }, '#6d6e6c', 5);
    stroked(ctx, function (g) { g.moveTo(84, 30); g.quadraticCurveTo(92, 16, 98, 22); }, '#c9b48a', 4);
    stroked(ctx, function (g) { g.moveTo(104, 20); g.quadraticCurveTo(112, 14, 116, 20); }, '#c9b48a', 4);
    stroked(ctx, function (g) { g.moveTo(98, 30); g.lineTo(108, 8); }, CREAM, 3);
    stroked(ctx, function (g) { g.moveTo(92, 10); g.lineTo(114, 28); }, CREAM, 3);
  });

  emblem('em_scope', function (ctx) {
    inked(ctx, circlePath(64, 64, 46), 'rgba(160,220,255,0.35)');
    stroked(ctx, function (g) { g.moveTo(64, 22); g.lineTo(64, 106); g.moveTo(22, 64); g.lineTo(106, 64); }, CREAM, 3);
    [-24, -12, 12, 24].forEach(function (d) {
      ctx.fillStyle = CREAM;
      ctx.beginPath(); ctx.arc(64 + d, 64, 3, 0, Math.PI * 2); ctx.arc(64, 64 + d, 3, 0, Math.PI * 2); ctx.fill();
    });
    inked(ctx, circlePath(64, 64, 5), '#ff3a3a', 3);
    stroked(ctx, circlePath(64, 64, 46), '#1b2a35', 5);
  });

  emblem('em_waves', function (ctx) {
    [[40, '#bfe9ff'], [66, '#5fb8ff'], [92, '#2d7ff9']].forEach(function (w) {
      stroked(ctx, function (g) {
        g.moveTo(10, w[0]);
        for (var x = 10; x < 118; x += 27) g.bezierCurveTo(x + 7, w[0] - 16, x + 20, w[0] - 16, x + 27, w[0]);
      }, w[1], 8);
    });
  });

  emblem('em_shield', function (ctx) {
    inked(ctx, function (g) {
      g.moveTo(64, 12); g.lineTo(104, 26); g.bezierCurveTo(104, 74, 88, 100, 64, 116);
      g.bezierCurveTo(40, 100, 24, 74, 24, 26); g.closePath();
    }, '#7fd1ff');
    stroked(ctx, function (g) { g.moveTo(44, 62); g.lineTo(58, 78); g.lineTo(86, 44); }, CREAM, 8);
  });

  emblem('em_compass', function (ctx) {
    stroked(ctx, circlePath(64, 64, 44), CREAM, 5);
    inked(ctx, poly([[64, 8], [74, 54], [120, 64], [74, 74], [64, 120], [54, 74], [8, 64], [54, 54]]), CREAM, 6);
    inked(ctx, poly([[64, 8], [74, 54], [64, 64], [54, 54]]), '#ff5a3c', 4);
    inked(ctx, circlePath(64, 64, 6), '#ffd24a', 3);
  });

  emblem('em_crate', function (ctx) {
    inked(ctx, function (g) { g.rect(20, 26, 88, 82); }, '#b07a45');
    ctx.strokeStyle = 'rgba(60,34,12,0.7)'; ctx.lineWidth = 3;
    [46, 66, 86].forEach(function (y) { ctx.beginPath(); ctx.moveTo(22, y); ctx.lineTo(106, y); ctx.stroke(); });
    stroked(ctx, function (g) { g.moveTo(26, 32); g.lineTo(102, 102); }, '#8a5226', 6);
    inked(ctx, function (g) { g.rect(54, 18, 20, 22); }, '#ffd24a', 5);
    ctx.fillStyle = '#1b130a';
    ctx.beginPath(); ctx.arc(64, 27, 4, 0, Math.PI * 2); ctx.fill(); ctx.fillRect(62, 28, 4, 8);
  });

  emblem('em_sparkle', function (ctx) {
    function sparkle(x, y, r, c) {
      inked(ctx, function (g) {
        g.moveTo(x, y - r); g.quadraticCurveTo(x + r * 0.16, y - r * 0.16, x + r, y);
        g.quadraticCurveTo(x + r * 0.16, y + r * 0.16, x, y + r);
        g.quadraticCurveTo(x - r * 0.16, y + r * 0.16, x - r, y);
        g.quadraticCurveTo(x - r * 0.16, y - r * 0.16, x, y - r); g.closePath();
      }, c, 6);
    }
    sparkle(58, 66, 46, '#ffe36b');
    sparkle(98, 28, 18, '#e2b8ff');
    sparkle(100, 98, 12, '#ffffff');
  });

  emblem('em_pumpkin', function (ctx) {
    stroked(ctx, function (g) { g.moveTo(64, 34); g.quadraticCurveTo(62, 18, 74, 12); }, '#4f8a2e', 7);
    inked(ctx, function (g) { g.ellipse(64, 74, 50, 40, 0, 0, Math.PI * 2); }, '#ff8c1a');
    ctx.strokeStyle = 'rgba(120,50,0,0.6)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.ellipse(64, 74, 20, 39, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = '#ffe36b';
    ctx.beginPath(); ctx.moveTo(38, 66); ctx.lineTo(54, 66); ctx.lineTo(46, 52); ctx.fill();
    ctx.beginPath(); ctx.moveTo(74, 66); ctx.lineTo(90, 66); ctx.lineTo(82, 52); ctx.fill();
    ctx.beginPath(); ctx.moveTo(34, 82); ctx.quadraticCurveTo(64, 108, 94, 82);
    ctx.lineTo(84, 86); ctx.lineTo(78, 80); ctx.lineTo(70, 88); ctx.lineTo(62, 80); ctx.lineTo(54, 88);
    ctx.lineTo(46, 80); ctx.lineTo(40, 86); ctx.closePath(); ctx.fill();
  });

  /* -------------------------------------------------- the holiday icons
     One picture for each year of each holiday (app/models/holidays/), drawn
     in a 128 box.  The same drawing does three jobs: a badge emblem (in
     colour, with the cream-and-ink look of the others), the stencil on the
     side of a crate (one ink colour, details knocked out), and the site's
     own decorations.  ``P`` fills a shape, ``K`` cuts a detail into it (in
     colour mode it is painted in the dark ink instead), ``L`` strokes a
     line. */
  function iconPen(ctx, mono, ink) {
    return {
      P: function (path, colour) {
        if (mono) {
          ctx.save(); ctx.beginPath(); path(ctx); ctx.fillStyle = ink; ctx.fill(); ctx.restore();
        } else {
          inked(ctx, path, colour, 7);
        }
      },
      K: function (path, colour) {
        ctx.save();
        if (mono) ctx.globalCompositeOperation = 'destination-out';
        ctx.beginPath(); path(ctx);
        ctx.fillStyle = mono ? '#000' : (colour || INK); ctx.fill();
        ctx.restore();
      },
      L: function (path, colour, width) {
        ctx.save();
        ctx.lineCap = 'round'; ctx.lineJoin = 'round';
        ctx.beginPath(); path(ctx);
        if (!mono) { ctx.lineWidth = (width || 6) + 6; ctx.strokeStyle = INK; ctx.stroke(); }
        ctx.lineWidth = width || 6; ctx.strokeStyle = mono ? ink : colour; ctx.stroke();
        ctx.restore();
      }
    };
  }
  function circlePath(x, y, r) { return function (g) { g.arc(x, y, r, 0, Math.PI * 2); }; }
  function polyPath(pts) {
    return function (g) {
      pts.forEach(function (q, i) { g[i ? 'lineTo' : 'moveTo'](q[0], q[1]); }); g.closePath();
    };
  }
  function starPath(x, y, r, n, inner, rot) {
    return function (g) {
      for (var i = 0; i < n * 2; i++) {
        var rr = i % 2 ? r * (inner || 0.45) : r;
        var a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2 + (rot || 0);
        g[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * rr, y + Math.sin(a) * rr);
      }
      g.closePath();
    };
  }
  function heartPath(x, y, s) {
    return function (g) {
      g.moveTo(x, y + s * 0.5);
      g.bezierCurveTo(x - s, y - s * 0.1, x - s * 0.5, y - s * 0.8, x, y - s * 0.32);
      g.bezierCurveTo(x + s * 0.5, y - s * 0.8, x + s, y - s * 0.1, x, y + s * 0.5);
    };
  }
  function eggPath(x, y, w, h) {
    return function (g) {
      g.moveTo(x, y - h);
      g.bezierCurveTo(x + w * 0.9, y - h, x + w * 1.1, y + h * 0.75, x, y + h * 0.82);
      g.bezierCurveTo(x - w * 1.1, y + h * 0.75, x - w * 0.9, y - h, x, y - h);
    };
  }

  var ICONS = {
    // -- New Year
    clock: function (t) {
      t.P(circlePath(64, 66, 48), '#fff4d6');
      for (var k = 0; k < 12; k++) {
        var a = k * Math.PI / 6;
        t.K(circlePath(64 + Math.sin(a) * 38, 66 - Math.cos(a) * 38, k % 3 ? 2.5 : 4.5));
      }
      t.L(function (g) { g.moveTo(64, 66); g.lineTo(60, 34); }, '#2a1a08', 6);
      t.L(function (g) { g.moveTo(64, 66); g.lineTo(64, 26); }, '#2a1a08', 4);
      t.P(circlePath(64, 66, 6), '#f2c230');
      t.P(starPath(104, 22, 14, 5), '#f2c230');
    },
    champagne: function (t) {
      t.P(polyPath([[30, 24], [58, 24], [52, 66], [36, 66]]), '#fff4d6');
      t.P(polyPath([[70, 24], [98, 24], [92, 66], [76, 66]]), '#fff4d6');
      t.K(polyPath([[34, 34], [54, 34], [51, 60], [37, 60]]), '#f2c230');
      t.K(polyPath([[74, 34], [94, 34], [91, 60], [77, 60]]), '#f2c230');
      t.P(function (g) { g.rect(41, 66, 6, 34); }, '#fff4d6');
      t.P(function (g) { g.rect(81, 66, 6, 34); }, '#fff4d6');
      t.P(function (g) { g.ellipse(44, 104, 16, 5, 0, 0, Math.PI * 2); }, '#fff4d6');
      t.P(function (g) { g.ellipse(84, 104, 16, 5, 0, 0, Math.PI * 2); }, '#fff4d6');
      t.P(starPath(64, 16, 10, 4, 0.35), '#ffe36b');
    },
    firework: function (t) {
      for (var k = 0; k < 12; k++) {
        var a = k * Math.PI / 6;
        t.L(function (g) {
          g.moveTo(64 + Math.cos(a) * 14, 54 + Math.sin(a) * 14);
          g.lineTo(64 + Math.cos(a) * 42, 54 + Math.sin(a) * 42);
        }, k % 2 ? '#ff3b4e' : '#ffcf3a', 6);
      }
      t.P(circlePath(64, 54, 10), '#fff4d6');
      t.P(polyPath([[58, 96], [70, 96], [68, 124], [60, 124]]), '#3cc8ff');
    },
    cassette: function (t) {
      t.P(function (g) { g.rect(18, 34, 92, 60); }, '#2a2a33');
      t.K(function (g) { g.rect(28, 42, 72, 26); }, '#ff2bd6');
      t.P(circlePath(46, 55, 9), '#fff4d6');
      t.P(circlePath(82, 55, 9), '#fff4d6');
      t.K(polyPath([[38, 94], [90, 94], [84, 80], [44, 80]]), '#19f0ff');
    },
    crystal: function (t) {
      t.P(polyPath([[64, 14], [100, 50], [64, 116], [28, 50]]), '#dff2ff');
      t.K(polyPath([[64, 14], [80, 50], [64, 116], [48, 50]]), '#9fd8ff');
      t.L(function (g) { g.moveTo(28, 50); g.lineTo(100, 50); }, '#5aa9e6', 3);
      t.P(starPath(104, 20, 10, 4, 0.3), '#ffffff');
    },
    // -- St. Patrick's
    shamrock: function (t) {
      t.P(heartPath(64, 42, 30), '#4fc46e');
      t.P(function (g) { g.save(); g.translate(42, 70); g.rotate(-2.1); heartPath(0, 0, 30)(g); g.restore(); }, '#4fc46e');
      t.P(function (g) { g.save(); g.translate(86, 70); g.rotate(2.1); heartPath(0, 0, 30)(g); g.restore(); }, '#4fc46e');
      t.L(function (g) { g.moveTo(64, 72); g.quadraticCurveTo(66, 100, 82, 118); }, '#2f8a3a', 7);
    },
    potogold: function (t) {
      t.P(function (g) { g.ellipse(64, 84, 44, 32, 0, 0, Math.PI * 2); }, '#2a2a2e');
      t.P(function (g) { g.ellipse(64, 56, 40, 10, 0, 0, Math.PI * 2); }, '#ffcf3a');
      [[48, 48], [64, 42], [80, 48], [56, 36], [72, 36]].forEach(function (q) {
        t.P(circlePath(q[0], q[1], 9), '#ffcf3a');
      });
      t.L(function (g) { g.moveTo(16, 30); g.quadraticCurveTo(64, -6, 112, 30); }, '#ff5a5a', 5);
    },
    rainbow: function (t) {
      ['#ff5a5a', '#ffb347', '#ffe36b', '#7dff9a', '#5ab4ff', '#b26bff'].forEach(function (c, i) {
        t.L(function (g) { g.arc(64, 90, 50 - i * 7, Math.PI, 0); }, c, 7);
      });
      t.P(function (g) { g.ellipse(26, 92, 20, 12, 0, 0, Math.PI * 2); }, '#fff4d6');
      t.P(function (g) { g.ellipse(102, 92, 20, 12, 0, 0, Math.PI * 2); }, '#fff4d6');
    },
    horseshoe: function (t) {
      t.L(function (g) { g.arc(64, 60, 36, Math.PI * 0.8, Math.PI * 2.2); }, '#c9ced6', 18);
      for (var k = 0; k < 6; k++) {
        var a = Math.PI * 0.9 + k * Math.PI * 1.2 / 5;
        t.K(circlePath(64 + Math.cos(a) * 36, 60 + Math.sin(a) * 36, 3));
      }
      t.P(heartPath(64, 70, 14), '#4fc46e');
    },
    fiddle: function (t) {
      t.P(function (g) {
        g.ellipse(64, 86, 26, 28, 0, 0, Math.PI * 2);
      }, '#b8642a');
      t.P(function (g) { g.ellipse(64, 50, 20, 20, 0, 0, Math.PI * 2); }, '#b8642a');
      t.P(function (g) { g.rect(60, 8, 8, 44); }, '#3a1d0c');
      t.K(function (g) { g.rect(54, 70, 4, 18); g.rect(70, 70, 4, 18); }, '#2a1a08');
      t.L(function (g) { g.moveTo(20, 30); g.lineTo(112, 104); }, '#e8d9b8', 4);
    },
    jackbox: function (t) {
      t.P(function (g) { g.rect(30, 64, 68, 52); }, '#2f8a3a');
      t.P(polyPath([[30, 64], [98, 64], [108, 52], [40, 52]]), '#4fc46e');
      t.L(function (g) { g.moveTo(64, 58); g.quadraticCurveTo(50, 48, 64, 40); g.quadraticCurveTo(78, 32, 64, 26); }, '#c9ced6', 5);
      t.P(circlePath(64, 18, 13), '#ffcf3a');
      t.P(polyPath([[50, 12], [78, 12], [74, 0], [54, 0]]), '#2f8a3a');
    },
    // -- Easter
    egg: function (t) {
      t.P(eggPath(64, 66, 40, 50), '#ffb3d8');
      t.K(function (g) {
        g.moveTo(26, 62); for (var x = 26; x <= 102; x += 12) g.lineTo(x, (x / 12) % 2 ? 54 : 66);
        g.lineTo(102, 72); g.lineTo(26, 72);
      }, '#7de0ff');
      [[48, 92], [64, 100], [80, 92]].forEach(function (q) { t.K(circlePath(q[0], q[1], 5), '#ffe36b'); });
    },
    bunny: function (t) {
      t.P(function (g) { g.ellipse(46, 34, 11, 30, -0.2, 0, Math.PI * 2); }, '#fff4d6');
      t.P(function (g) { g.ellipse(82, 34, 11, 30, 0.2, 0, Math.PI * 2); }, '#fff4d6');
      t.K(function (g) { g.ellipse(46, 36, 5, 20, -0.2, 0, Math.PI * 2); }, '#ffb3d8');
      t.K(function (g) { g.ellipse(82, 36, 5, 20, 0.2, 0, Math.PI * 2); }, '#ffb3d8');
      t.P(circlePath(64, 84, 36), '#fff4d6');
      t.K(circlePath(52, 78, 4)); t.K(circlePath(76, 78, 4));
      t.K(heartPath(64, 92, 7), '#ff7ab8');
    },
    chick: function (t) {
      t.P(circlePath(64, 74, 40), '#ffe36b');
      t.K(circlePath(52, 64, 5)); t.K(circlePath(76, 64, 5));
      t.K(polyPath([[56, 78], [72, 78], [64, 90]]), '#ff8c1a');
      t.P(polyPath([[24, 112], [104, 112], [96, 94], [84, 104], [74, 92], [64, 104], [54, 92], [44, 104], [32, 94]]), '#fff4d6');
    },
    chocolate: function (t) {
      t.P(function (g) { g.rect(26, 22, 76, 92); }, '#5a3018');
      for (var r = 0; r < 3; r++) {
        for (var c = 0; c < 2; c++) {
          t.K(function (g) { g.rect(34 + c * 32, 30 + r * 26, 28, 22); }, '#7a4428');
        }
      }
      t.P(polyPath([[26, 80], [102, 64], [102, 114], [26, 114]]), '#c9ced6');
    },
    faberge: function (t) {
      t.P(eggPath(64, 70, 38, 48), '#b26bff');
      t.L(function (g) { g.moveTo(28, 60); g.quadraticCurveTo(64, 72, 100, 60); }, '#f2c230', 5);
      t.L(function (g) { g.moveTo(30, 84); g.quadraticCurveTo(64, 96, 98, 84); }, '#f2c230', 5);
      t.P(polyPath([[64, 30], [72, 40], [64, 50], [56, 40]]), '#7de0ff');
      t.P(starPath(64, 14, 10, 5), '#f2c230');
    },
    // -- the Fourth of July
    spangle: function (t) {
      t.P(starPath(64, 64, 52, 5, 0.42), '#f2f3f3');
      t.K(function (g) { g.rect(40, 58, 48, 8); }, '#c4281c');
      t.K(function (g) { g.rect(46, 74, 36, 8); }, '#c4281c');
      t.K(starPath(64, 44, 9, 5), '#2f5fa8');
    },
    grill: function (t) {
      t.P(function (g) { g.arc(64, 60, 44, 0, Math.PI); g.closePath(); }, '#2a2a2e');
      t.L(function (g) { g.moveTo(40, 100); g.lineTo(32, 122); g.moveTo(88, 100); g.lineTo(96, 122); }, '#2a2a2e', 6);
      t.P(function (g) { g.rect(22, 52, 84, 8); }, '#c9ced6');
      t.L(function (g) { g.moveTo(44, 46); g.quadraticCurveTo(40, 30, 48, 20); g.moveTo(64, 46); g.quadraticCurveTo(60, 28, 68, 14); g.moveTo(84, 46); g.quadraticCurveTo(80, 30, 88, 20); }, '#c9ced6', 4);
    },
    torch: function (t) {
      t.P(polyPath([[50, 62], [78, 62], [70, 120], [58, 120]]), '#c9a227');
      t.P(function (g) { g.rect(46, 56, 36, 10); }, '#e0b23a');
      t.P(function (g) {
        g.moveTo(64, 6); g.bezierCurveTo(90, 30, 84, 56, 64, 56); g.bezierCurveTo(44, 56, 38, 30, 64, 6);
      }, '#ff8c1a');
      t.K(function (g) { g.moveTo(64, 24); g.bezierCurveTo(76, 38, 72, 52, 64, 52); g.bezierCurveTo(56, 52, 52, 38, 64, 24); }, '#ffe36b');
    },
    eagle: function (t) {
      t.P(function (g) {
        g.moveTo(64, 50); g.bezierCurveTo(40, 20, 14, 30, 6, 46); g.bezierCurveTo(30, 44, 40, 60, 54, 70);
        g.lineTo(74, 70); g.bezierCurveTo(88, 60, 98, 44, 122, 46); g.bezierCurveTo(114, 30, 88, 20, 64, 50);
      }, '#6a4a2a');
      t.P(circlePath(64, 50, 12), '#fff4d6');
      t.K(polyPath([[64, 54], [76, 56], [66, 62]]), '#ffcf3a');
      t.P(polyPath([[52, 70], [76, 70], [72, 100], [56, 100]]), '#6a4a2a');
      t.P(polyPath([[54, 100], [74, 100], [80, 118], [48, 118]]), '#f2f3f3');
    },
    libertybell: function (t) {
      t.P(function (g) {
        g.moveTo(40, 30); g.quadraticCurveTo(64, 14, 88, 30); g.lineTo(96, 88);
        g.quadraticCurveTo(108, 100, 110, 104); g.lineTo(18, 104); g.quadraticCurveTo(20, 100, 32, 88);
        g.closePath();
      }, '#b8862e');
      t.L(function (g) { g.moveTo(56, 44); g.lineTo(62, 62); g.lineTo(58, 76); g.lineTo(64, 92); }, '#2a1a08', 3);
      t.P(circlePath(64, 112, 8), '#6a4a2a');
      t.P(function (g) { g.rect(56, 8, 16, 12); }, '#6a4a2a');
    },
    // -- Halloween
    coffin: function (t) {
      t.P(polyPath([[48, 8], [80, 8], [98, 34], [84, 120], [44, 120], [30, 34]]), '#5a3a28');
      t.K(function (g) { g.rect(60, 30, 8, 52); g.rect(46, 44, 36, 8); }, '#fff4d6');
    },
    cauldron: function (t) {
      t.P(function (g) { g.ellipse(64, 82, 46, 36, 0, 0, Math.PI * 2); }, '#2a2a2e');
      t.P(function (g) { g.ellipse(64, 52, 46, 10, 0, 0, Math.PI * 2); }, '#6bff9a');
      [[48, 36, 9], [70, 28, 12], [86, 40, 7]].forEach(function (q) {
        t.P(circlePath(q[0], q[1], q[2]), '#6bff9a');
      });
      t.L(function (g) { g.moveTo(34, 114); g.lineTo(28, 124); g.moveTo(94, 114); g.lineTo(100, 124); }, '#2a2a2e', 6);
    },
    manor: function (t) {
      t.P(polyPath([[20, 120], [20, 60], [44, 36], [64, 52], [84, 20], [108, 50], [108, 120]]), '#3a2a4a');
      [[34, 76], [70, 70], [90, 82], [52, 96], [86, 104]].forEach(function (q) {
        t.K(function (g) { g.rect(q[0], q[1], 10, 12); }, '#ffcf3a');
      });
      t.P(circlePath(104, 18, 12), '#fff4d6');
    },
    circustent: function (t) {
      t.P(polyPath([[64, 10], [118, 70], [10, 70]]), '#c4281c');
      t.K(polyPath([[64, 10], [76, 70], [52, 70]]), '#f2f3f3');
      t.K(polyPath([[64, 10], [104, 70], [94, 70]]), '#f2f3f3');
      t.K(polyPath([[64, 10], [34, 70], [24, 70]]), '#f2f3f3');
      t.P(function (g) { g.rect(16, 70, 96, 46); }, '#7a2a6a');
      t.K(polyPath([[52, 116], [64, 84], [76, 116]]), '#1a0d26');
      t.P(polyPath([[64, 10], [64, -2], [80, 4]]), '#ffcf3a');
    },
    pumpkin: function (t) {
      t.L(function (g) { g.moveTo(64, 34); g.quadraticCurveTo(62, 18, 74, 12); }, '#4f8a2e', 7);
      t.P(function (g) { g.ellipse(64, 74, 50, 40, 0, 0, Math.PI * 2); }, '#ff8c1a');
      t.K(polyPath([[38, 66], [54, 66], [46, 52]]), '#ffe36b');
      t.K(polyPath([[74, 66], [90, 66], [82, 52]]), '#ffe36b');
      t.K(function (g) {
        g.moveTo(34, 82); g.quadraticCurveTo(64, 108, 94, 82); g.lineTo(84, 86); g.lineTo(78, 80);
        g.lineTo(70, 88); g.lineTo(62, 80); g.lineTo(54, 88); g.lineTo(46, 80); g.lineTo(40, 86);
      }, '#ffe36b');
    },
    // -- Christmas
    gift: function (t) {
      t.P(function (g) { g.rect(22, 52, 84, 66); }, '#c4281c');
      t.P(function (g) { g.rect(16, 40, 96, 18); }, '#a8201a');
      t.K(function (g) { g.rect(58, 40, 12, 78); }, '#2fa84f');
      t.P(function (g) { g.ellipse(48, 32, 18, 10, 0.4, 0, Math.PI * 2); }, '#2fa84f');
      t.P(function (g) { g.ellipse(80, 32, 18, 10, -0.4, 0, Math.PI * 2); }, '#2fa84f');
      t.P(circlePath(64, 38, 8), '#3cc85a');
    },
    gingerbread: function (t) {
      t.P(function (g) {
        g.arc(64, 30, 20, 0, Math.PI * 2);
        g.moveTo(44, 48); g.lineTo(84, 48); g.lineTo(112, 62); g.lineTo(104, 76); g.lineTo(84, 70);
        g.lineTo(90, 112); g.lineTo(74, 118); g.lineTo(64, 92); g.lineTo(54, 118); g.lineTo(38, 112);
        g.lineTo(44, 70); g.lineTo(24, 76); g.lineTo(16, 62); g.closePath();
      }, '#b8642a');
      t.K(circlePath(57, 28, 3), '#fff4d6'); t.K(circlePath(71, 28, 3), '#fff4d6');
      t.L(function (g) { g.arc(64, 34, 8, 0.3, Math.PI - 0.3); }, '#fff4d6', 3);
      [[64, 60], [64, 74]].forEach(function (q) { t.K(circlePath(q[0], q[1], 4), '#ff5a5a'); });
    },
    train: function (t) {
      t.P(function (g) { g.rect(20, 50, 64, 46); }, '#c4281c');
      t.P(function (g) { g.rect(70, 30, 34, 66); }, '#2a2a2e');
      t.P(function (g) { g.rect(28, 30, 16, 22); }, '#2a2a2e');
      t.K(function (g) { g.rect(78, 38, 18, 18); }, '#ffcf3a');
      [[36, 104], [64, 104], [92, 104]].forEach(function (q) { t.P(circlePath(q[0], q[1], 12), '#f2c230'); });
      t.P(circlePath(30, 18, 8), '#e8eef5');
    },
    krampus: function (t) {
      t.P(function (g) { g.moveTo(40, 54); g.bezierCurveTo(14, 40, 18, 12, 30, 4); g.bezierCurveTo(30, 24, 40, 34, 54, 42); g.closePath(); }, '#e8dcc4');
      t.P(function (g) { g.moveTo(88, 54); g.bezierCurveTo(114, 40, 110, 12, 98, 4); g.bezierCurveTo(98, 24, 88, 34, 74, 42); g.closePath(); }, '#e8dcc4');
      t.P(function (g) { g.ellipse(64, 76, 34, 40, 0, 0, Math.PI * 2); }, '#3a2a2a');
      t.K(polyPath([[46, 66], [58, 70], [48, 76]]), '#ff3b3b');
      t.K(polyPath([[82, 66], [70, 70], [80, 76]]), '#ff3b3b');
      t.K(polyPath([[50, 96], [78, 96], [64, 112]]), '#c4281c');
    },
    snowflake: function (t) {
      for (var k = 0; k < 6; k++) {
        var a = k * Math.PI / 3;
        t.L(function (g) {
          g.moveTo(64, 64); g.lineTo(64 + Math.cos(a) * 50, 64 + Math.sin(a) * 50);
          var bx = 64 + Math.cos(a) * 30, by = 64 + Math.sin(a) * 30;
          g.moveTo(bx, by); g.lineTo(bx + Math.cos(a + 0.7) * 14, by + Math.sin(a + 0.7) * 14);
          g.moveTo(bx, by); g.lineTo(bx + Math.cos(a - 0.7) * 14, by + Math.sin(a - 0.7) * 14);
        }, '#e8f8ff', 6);
      }
      t.P(circlePath(64, 64, 9), '#9fd8ff');
    },
    aurora: function (t) {
      ['#7dff9a', '#5ae8d8', '#b26bff'].forEach(function (c, i) {
        t.L(function (g) {
          g.moveTo(10, 60 - i * 12); g.bezierCurveTo(40, 20 - i * 10, 80, 90 - i * 10, 118, 40 - i * 12);
        }, c, 9);
      });
      t.P(starPath(28, 100, 10, 5), '#e8f8ff');
      t.P(starPath(96, 104, 7, 5), '#e8f8ff');
    },
    tree: function (t) {
      t.P(polyPath([[64, 6], [98, 50], [82, 50], [108, 84], [88, 84], [116, 112], [12, 112],
                    [40, 84], [20, 84], [46, 50], [30, 50]]), '#2fa84f');
      t.P(function (g) { g.rect(56, 112, 16, 14); }, '#6a4a2a');
      [[54, 44], [76, 70], [48, 90], [84, 98]].forEach(function (q, i) {
        t.K(circlePath(q[0], q[1], 5), ['#ff5a5a', '#ffcf3a', '#5ab4ff', '#ff5a5a'][i]);
      });
      t.P(starPath(64, 8, 10, 5), '#ffcf3a');
    }
  };

  function drawIcon(ctx, name, x, y, size, mono, ink) {
    var fn = ICONS[name];
    if (!fn) return false;
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(size / CELL, size / CELL);
    fn(iconPen(ctx, !!mono, ink || '#000'));
    ctx.restore();
    return true;
  }
  Textures.drawIcon = drawIcon;
  Textures.icons = Object.keys(ICONS);
  Object.keys(ICONS).forEach(function (name) {
    emblem('em_' + name, function (ctx) { drawIcon(ctx, name, 0, 0, CELL, false); });
  });
  // a few emblems go by older names
  emblem('em_champagne', function (ctx) { drawIcon(ctx, 'champagne', 0, 0, CELL, false); });

  /* A crate's stencil: a line of lettering over the icon and a line under
     it, sprayed in one ink through a cardboard template -- or, for the
     fancier crates, gilded or lit.  ``frame`` is 'box', 'round' or none. */
  function stencil(opts) {
    return function (ctx) {
      var ink = opts.ink || 'rgba(25,18,10,0.82)';
      var font = opts.font || 'Verdana, sans-serif';
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      if (opts.glow) { ctx.shadowColor = opts.glow; ctx.shadowBlur = 8; }
      ctx.fillStyle = ink;
      ctx.font = 'bold ' + (opts.size || 17) + 'px ' + font;
      if (opts.top) ctx.fillText(opts.top, 64, 16);
      ctx.font = 'bold ' + (opts.size2 || 15) + 'px ' + font;
      if (opts.bottom) ctx.fillText(opts.bottom, 64, 113);
      ctx.shadowBlur = 0;
      if (opts.frame === 'box') {
        ctx.strokeStyle = ink; ctx.lineWidth = 4; ctx.strokeRect(14, 28, 100, 72);
      } else if (opts.frame === 'round') {
        ctx.strokeStyle = ink; ctx.lineWidth = 4;
        ctx.beginPath(); ctx.arc(64, 64, 38, 0, Math.PI * 2); ctx.stroke();
      }
      drawIcon(ctx, opts.icon, 34, 34, 60, !opts.colour, ink);
    };
  }

  /* ----------------------------------------------------------- New Year
     The decals the New Year crates (2022 to 2026) are printed with. */

  // a clock dial: numerals, minute ticks, a cream face (the hands are parts)
  painter('clockface', function (ctx) {
    var g = ctx.createRadialGradient(56, 52, 8, 64, 64, 64);
    g.addColorStop(0, '#fffdf4'); g.addColorStop(1, '#e8dcc0');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#2a1a08';
    for (var k = 0; k < 60; k++) {
      var a = k * Math.PI / 30, big = k % 5 === 0;
      ctx.lineWidth = big ? 3 : 1;
      ctx.beginPath();
      ctx.moveTo(64 + Math.sin(a) * (big ? 50 : 54), 64 - Math.cos(a) * (big ? 50 : 54));
      ctx.lineTo(64 + Math.sin(a) * 59, 64 - Math.cos(a) * 59);
      ctx.stroke();
    }
    ctx.fillStyle = '#2a1a08'; ctx.font = 'bold 13px Georgia, serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var numerals = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
    for (k = 0; k < 12; k++) {
      var b = k * Math.PI / 6;
      ctx.fillText(numerals[k], 64 + Math.sin(b) * 40, 64 - Math.cos(b) * 40);
    }
  });

  // the first sunrise of 2022, across a visor
  painter('sunrise', function (ctx) {
    var sky = ctx.createLinearGradient(0, 0, 0, CELL);
    sky.addColorStop(0, '#2b2f6a'); sky.addColorStop(0.55, '#ff7a5a'); sky.addColorStop(1, '#ffd36a');
    ctx.fillStyle = sky; ctx.fillRect(0, 20, CELL, 88);
    ctx.fillStyle = '#fff3b0';
    ctx.beginPath(); ctx.arc(64, 96, 30, Math.PI, 0); ctx.fill();
    ctx.strokeStyle = 'rgba(255,243,176,0.8)'; ctx.lineWidth = 3;
    for (var k = 0; k < 7; k++) {
      var a = Math.PI + (k + 0.5) * Math.PI / 7;
      ctx.beginPath(); ctx.moveTo(64 + Math.cos(a) * 36, 96 + Math.sin(a) * 36);
      ctx.lineTo(64 + Math.cos(a) * 52, 96 + Math.sin(a) * 52); ctx.stroke();
    }
    ctx.fillStyle = '#141d45'; ctx.font = 'bold 16px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.fillText('2022', 64, 34);
  });

  // a sweater print: a gold clock on navy
  painter('tee_clock', function (ctx) {
    ctx.fillStyle = '#f2c230';
    ctx.beginPath(); ctx.arc(64, 60, 34, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#fff8e0';
    ctx.beginPath(); ctx.arc(64, 60, 28, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#141d45'; ctx.lineWidth = 4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(64, 60); ctx.lineTo(60, 40); ctx.moveTo(64, 60); ctx.lineTo(64, 36);
    ctx.stroke();
    ctx.fillStyle = '#f2c230'; ctx.font = 'bold 15px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.fillText('00:00', 64, 112);
  });

  // sequins: overlapping discs, each catching its own light
  painter('sequins', function (ctx) {
    var rnd = scatter(43);
    for (var row = 0; row < 11; row++) {
      for (var col = 0; col < 11; col++) {
        var x = col * 12 + (row % 2 ? 6 : 0), y = row * 12;
        var lit = rnd();
        around(ctx, x, y, function (g) {
          g.fillStyle = 'rgba(0,0,0,0.25)';
          g.beginPath(); g.arc(0.6, 0.8, 6.2, 0, Math.PI * 2); g.fill();
          g.fillStyle = lit > 0.7 ? 'rgba(255,255,255,0.75)' : (lit > 0.35 ? 'rgba(255,255,255,0.28)'
                                                                          : 'rgba(0,0,0,0.12)');
          g.beginPath(); g.arc(0, 0, 5.4, 0, Math.PI * 2); g.fill();
          g.fillStyle = 'rgba(0,0,0,0.35)';
          g.beginPath(); g.arc(0, 0, 1.2, 0, Math.PI * 2); g.fill();
        });
      }
    }
  });

  // a fascinator's veil
  painter('netting', function (ctx) {
    ctx.strokeStyle = 'rgba(20,16,24,0.9)'; ctx.lineWidth = 1.4;
    for (var k = -CELL; k < CELL * 2; k += 10) {
      ctx.beginPath(); ctx.moveTo(k, 0); ctx.lineTo(k + CELL, CELL); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(k, CELL); ctx.lineTo(k + CELL, 0); ctx.stroke();
    }
    ctx.fillStyle = 'rgba(20,16,24,0.9)';
    for (var d = 0; d < 9; d++) {
      ctx.beginPath(); ctx.arc(14 + (d * 37) % 100, 18 + (d * 23) % 92, 2.6, 0, Math.PI * 2); ctx.fill();
    }
  });

  // a record: grooves, a sheen and the label left to the part beneath
  painter('vinyl', function (ctx) {
    ctx.fillStyle = '#141018'; ctx.fillRect(0, 0, CELL, CELL);
    for (var r = 22; r < 64; r += 2) {
      ctx.strokeStyle = r % 4 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.5)';
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(64, 64, r, 0, Math.PI * 2); ctx.stroke();
    }
    var sheen = ctx.createLinearGradient(0, 0, CELL, CELL);
    sheen.addColorStop(0.35, 'rgba(255,255,255,0)'); sheen.addColorStop(0.5, 'rgba(255,255,255,0.16)');
    sheen.addColorStop(0.65, 'rgba(255,255,255,0)');
    ctx.fillStyle = sheen; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#ff2bd6'; ctx.beginPath(); ctx.arc(64, 64, 20, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#141018'; ctx.beginPath(); ctx.arc(64, 64, 3, 0, Math.PI * 2); ctx.fill();
  });

  // gold filigree: scrolls and dots over a gilded ground
  painter('filigree', function (ctx) {
    ctx.strokeStyle = 'rgba(90,60,10,0.55)'; ctx.lineWidth = 2.2; ctx.lineCap = 'round';
    for (var row = 0; row < 4; row++) {
      for (var col = 0; col < 4; col++) {
        var x = col * 32 + 16, y = row * 32 + 16;
        around(ctx, x, y, function (g) {
          g.beginPath(); g.arc(-6, 0, 7, -Math.PI / 2, Math.PI); g.stroke();
          g.beginPath(); g.arc(6, 0, 7, 0, Math.PI * 1.5); g.stroke();
          g.fillStyle = 'rgba(255,248,210,0.6)';
          g.beginPath(); g.arc(0, -10, 2, 0, Math.PI * 2); g.fill();
        });
      }
    }
  });

  // the tailcoat: white shirt front, black tie, gold sequin lapels
  painter('tee_tailcoat', function (ctx) {
    ctx.fillStyle = '#f6f4ee';
    ctx.beginPath(); ctx.moveTo(48, 0); ctx.lineTo(80, 0); ctx.lineTo(72, 128); ctx.lineTo(56, 128);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#e8c46a';
    ctx.beginPath(); ctx.moveTo(30, 0); ctx.lineTo(48, 0); ctx.lineTo(60, 70); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(98, 0); ctx.lineTo(80, 0); ctx.lineTo(68, 70); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#f6f4ee';
    ctx.beginPath(); ctx.moveTo(52, 10); ctx.lineTo(64, 18); ctx.lineTo(52, 26); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(76, 10); ctx.lineTo(64, 18); ctx.lineTo(76, 26); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#141019';
    [50, 74, 98].forEach(function (y) { ctx.beginPath(); ctx.arc(64, y, 3, 0, Math.PI * 2); ctx.fill(); });
  });

  // red firecracker paper: gold characters in rows
  painter('firecracker', function (ctx) {
    ctx.strokeStyle = 'rgba(255,214,90,0.75)'; ctx.lineWidth = 2;
    for (var row = 0; row < 5; row++) {
      for (var col = 0; col < 4; col++) {
        var x = col * 32 + (row % 2 ? 16 : 0), y = row * 26 + 13;
        around(ctx, x, y, function (g) {
          g.beginPath(); g.moveTo(-6, -6); g.lineTo(6, -6); g.moveTo(0, -8); g.lineTo(0, 7);
          g.moveTo(-5, 1); g.lineTo(5, 1); g.moveTo(-6, 7); g.lineTo(6, 7); g.stroke();
        });
      }
    }
  });

  // the pyro crew's back print
  painter('tee_rocket', function (ctx) {
    ctx.fillStyle = '#2b2b30';
    ctx.beginPath(); ctx.moveTo(64, 14); ctx.lineTo(78, 40); ctx.lineTo(78, 92); ctx.lineTo(50, 92);
    ctx.lineTo(50, 40); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#ffcf3a';
    ctx.beginPath(); ctx.moveTo(56, 92); ctx.lineTo(72, 92); ctx.lineTo(64, 118); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#2b2b30'; ctx.font = 'bold 12px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.fillText('PYRO CREW', 64, 124);
  });

  // a synthwave grid in perspective-free neon: magenta lines on transparent
  painter('neongrid', function (ctx) {
    ctx.strokeStyle = 'rgba(255,43,214,0.85)'; ctx.lineWidth = 2;
    for (var k = 0; k <= CELL; k += 16) {
      ctx.beginPath(); ctx.moveTo(k, 0); ctx.lineTo(k, CELL); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(0, k); ctx.lineTo(CELL, k); ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(25,240,255,0.55)'; ctx.lineWidth = 1;
    for (k = 8; k <= CELL; k += 16) {
      ctx.beginPath(); ctx.moveTo(0, k); ctx.lineTo(CELL, k); ctx.stroke();
    }
  });

  // mirror tiles for a disco ball: a grid of facets, each its own brightness
  painter('mirror', function (ctx) {
    var rnd = scatter(53);
    for (var row = 0; row < 12; row++) {
      for (var col = 0; col < 12; col++) {
        var v = rnd();
        ctx.fillStyle = v > 0.85 ? 'rgba(255,255,255,0.95)' : (v > 0.5 ? 'rgba(255,255,255,0.35)'
                                                                        : 'rgba(30,40,60,0.35)');
        ctx.fillRect(col * 10.67 + 1, row * 10.67 + 1, 8.7, 8.7);
        if (v > 0.93) {
          ctx.fillStyle = ['rgba(255,43,214,0.6)', 'rgba(25,240,255,0.6)'][col % 2];
          ctx.fillRect(col * 10.67 + 1, row * 10.67 + 1, 8.7, 8.7);
        }
      }
    }
  });

  // a cassette label
  painter('cassette', function (ctx) {
    ctx.fillStyle = '#f4f0e6'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#ff2bd6'; ctx.fillRect(0, 0, CELL, 22);
    ctx.fillStyle = '#19f0ff'; ctx.fillRect(0, 22, CELL, 8);
    ctx.fillStyle = '#2a2a33'; ctx.font = 'bold 15px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.fillText('MIDNIGHT MIX', 64, 50);
    ctx.font = 'bold 12px Verdana, sans-serif'; ctx.fillText('SIDE A  2025', 64, 70);
    ctx.fillStyle = '#2a2a33';
    ctx.fillRect(28, 84, 72, 26);
    ctx.fillStyle = '#f4f0e6';
    ctx.beginPath(); ctx.arc(44, 97, 8, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(84, 97, 8, 0, Math.PI * 2); ctx.fill();
  });

  // a sunset over a grid, for a synthwave visor
  painter('sunset_grid', function (ctx) {
    var sky = ctx.createLinearGradient(0, 0, 0, 72);
    sky.addColorStop(0, '#2a0a4a'); sky.addColorStop(1, '#ff2bd6');
    ctx.fillStyle = sky; ctx.fillRect(0, 0, CELL, 72);
    var sun = ctx.createLinearGradient(0, 30, 0, 72);
    sun.addColorStop(0, '#ffe36b'); sun.addColorStop(1, '#ff4fa0');
    ctx.fillStyle = sun;
    ctx.beginPath(); ctx.arc(64, 72, 30, Math.PI, 0); ctx.fill();
    ctx.fillStyle = '#2a0a4a';
    for (var k = 0; k < 4; k++) ctx.fillRect(30, 52 + k * 5, 68, 2);
    ctx.fillStyle = '#0d0221'; ctx.fillRect(0, 72, CELL, 56);
    ctx.strokeStyle = '#19f0ff'; ctx.lineWidth = 1.5;
    for (k = -8; k <= 8; k++) {
      ctx.beginPath(); ctx.moveTo(64 + k * 4, 72); ctx.lineTo(64 + k * 22, 128); ctx.stroke();
    }
    for (k = 0; k < 6; k++) {
      var y = 72 + Math.pow(k / 5, 1.6) * 56;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(CELL, y); ctx.stroke();
    }
  });

  // piano keys, for the keytar
  painter('keys', function (ctx) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#7a7d84'; ctx.lineWidth = 1;
    for (var k = 0; k <= 16; k++) {
      ctx.beginPath(); ctx.moveTo(k * 8, 0); ctx.lineTo(k * 8, CELL); ctx.stroke();
    }
    ctx.fillStyle = '#1a1a22';
    [1, 2, 4, 5, 6, 8, 9, 11, 12, 13, 15].forEach(function (k) { ctx.fillRect(k * 8 - 2.5, 0, 5, 76); });
  });

  // frosted glass: a bloom of frost from the corners and a fine grain
  painter('frost', function (ctx) {
    var rnd = scatter(61);
    ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = 1.2;
    for (var k = 0; k < 26; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, len = 8 + rnd() * 16, a = rnd() * Math.PI * 2;
      around(ctx, x, y, function (g) {
        g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * len, Math.sin(a) * len);
        g.moveTo(Math.cos(a) * len * 0.5, Math.sin(a) * len * 0.5);
        g.lineTo(Math.cos(a + 0.6) * len * 0.8, Math.sin(a + 0.6) * len * 0.8); g.stroke();
      });
    }
    for (k = 0; k < 400; k++) {
      ctx.fillStyle = 'rgba(255,255,255,' + (0.05 + rnd() * 0.2) + ')';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 1.5, 1.5);
    }
  });

  // an LED ticker
  painter('ticker', function (ctx) {
    ctx.fillStyle = '#05080e'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#ff5a3a'; ctx.font = 'bold 30px Courier New, monospace';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.shadowColor = '#ff5a3a'; ctx.shadowBlur = 6;
    ctx.fillText('3..2..1', 64, 64);
    ctx.shadowBlur = 0;
    ctx.fillStyle = 'rgba(0,0,0,0.5)';
    for (var k = 0; k < CELL; k += 4) { ctx.fillRect(k, 0, 1, CELL); ctx.fillRect(0, k, CELL, 1); }
  });

  // a card crown's cut-out year and a scatter of confetti
  painter('year2026', function (ctx) {
    ctx.fillStyle = 'rgba(27,44,74,0.9)'; ctx.font = 'bold 26px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('2026', 32, 92); ctx.fillText('2026', 96, 92);
    var rnd = scatter(71);
    for (var k = 0; k < 18; k++) {
      ctx.fillStyle = ['#ff6ad5', '#9fd8ff', '#ffd36a'][k % 3];
      ctx.fillRect(rnd() * CELL, 20 + rnd() * 40, 5, 3);
    }
  });

  painter('stencil_ny22', stencil({ top: 'FIRST LIGHT', bottom: '01.01.2022', icon: 'clock',
                                    ink: 'rgba(242,194,48,0.92)', frame: 'box' }));
  painter('stencil_ny23', stencil({ top: 'GLITTERFALL', bottom: 'GALA  2023', icon: 'champagne',
                                    ink: 'rgba(232,196,106,0.95)', font: 'Georgia, serif',
                                    frame: 'round' }));
  painter('stencil_ny24', stencil({ top: 'ROCKET RALLY', bottom: 'HANDLE WITH JOY', icon: 'firework',
                                    ink: 'rgba(20,20,24,0.85)', frame: 'box', size2: 12 }));
  painter('stencil_ny25', stencil({ top: 'NEON MIDNIGHT', bottom: '- 2025 -', icon: 'cassette',
                                    ink: 'rgba(255,43,214,0.95)', glow: '#ff2bd6', size: 15 }));
  painter('stencil_ny26', stencil({ top: 'CRYSTAL', bottom: 'COUNTDOWN 2026', icon: 'crystal',
                                    ink: 'rgba(223,242,255,0.95)', glow: '#9fd8ff', size2: 13 }));

  /* ----------------------------------------------------------- Halloween
     The decals of the Halloween crates, 2022 to 2025 (2026's are above). */

  // R.I.P. cut into weathered stone, with a crack and some lichen
  painter('tombstone', function (ctx) {
    var rnd = scatter(71);
    ctx.fillStyle = '#9a9ea3'; ctx.fillRect(0, 0, CELL, CELL);
    for (var k = 0; k < 140; k++) {
      ctx.fillStyle = 'rgba(' + (rnd() > 0.5 ? '255,255,255' : '40,44,48') + ',' + (0.05 + rnd() * 0.1) + ')';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 2 + rnd() * 5, 2 + rnd() * 5);
    }
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 30px Georgia, serif';
    ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.fillText('R.I.P.', 65, 47);
    ctx.fillStyle = '#3f4347'; ctx.fillText('R.I.P.', 64, 46);
    ctx.font = 'bold 12px Georgia, serif';
    ctx.fillText('HERE LIES', 64, 76);
    ctx.fillText('???', 64, 92);
    ctx.strokeStyle = '#3f4347'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(98, 8); ctx.lineTo(90, 30); ctx.lineTo(96, 42); ctx.lineTo(88, 60); ctx.stroke();
    ctx.fillStyle = 'rgba(110,140,70,0.55)';
    for (k = 0; k < 9; k++) {
      ctx.beginPath(); ctx.arc(8 + rnd() * 30, 100 + rnd() * 26, 3 + rnd() * 5, 0, Math.PI * 2); ctx.fill();
    }
  });

  // a cobweb: spokes and a spiral, on nothing (drawn with a = -1)
  painter('cobweb', function (ctx) {
    ctx.strokeStyle = 'rgba(240,244,248,0.85)'; ctx.lineWidth = 1.5;
    var cx = 10, cy = 10, spokes = 7;
    for (var k = 0; k < spokes; k++) {
      var a = (k / (spokes - 1)) * Math.PI / 2;
      ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(a) * 130, cy + Math.sin(a) * 130); ctx.stroke();
    }
    for (var r = 18; r < 130; r += 14) {
      ctx.beginPath();
      for (k = 0; k < spokes; k++) {
        var b = (k / (spokes - 1)) * Math.PI / 2;
        var sag = k % 2 ? 0.92 : 1;
        var x = cx + Math.cos(b) * r * sag, y = cy + Math.sin(b) * r * sag;
        if (k === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
  });

  // a ribcage in glow ink, on a black tee
  painter('tee_ribs', function (ctx) {
    ctx.fillStyle = '#e8fff0'; ctx.strokeStyle = '#e8fff0';
    ctx.shadowColor = '#9fe870'; ctx.shadowBlur = 6;
    ctx.fillRect(60, 14, 8, 92);
    ctx.lineWidth = 6; ctx.lineCap = 'round';
    for (var k = 0; k < 5; k++) {
      var y = 26 + k * 15, w = 40 - Math.abs(k - 1.5) * 4;
      ctx.beginPath(); ctx.moveTo(60, y); ctx.quadraticCurveTo(60 - w, y - 4, 64 - w - 4, y + 12); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(68, y); ctx.quadraticCurveTo(68 + w, y - 4, 64 + w + 4, y + 12); ctx.stroke();
    }
    ctx.beginPath(); ctx.arc(64, 112, 12, Math.PI, 0); ctx.fill();
    ctx.shadowBlur = 0;
  });

  painter('stencil_hw22', stencil({ top: 'GRAVEYARD', bottom: 'SHIFT  2022', icon: 'coffin',
                                    ink: 'rgba(159,232,112,0.9)', glow: '#6bff9a', frame: 'box' }));

  // the night sky inside a cloak: deep purple, scattered stars, a few bright
  painter('starfield', function (ctx) {
    var rnd = scatter(83);
    var g = ctx.createLinearGradient(0, 0, 0, CELL);
    g.addColorStop(0, '#1a0d2a'); g.addColorStop(1, '#2a1640');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    for (var k = 0; k < 70; k++) {
      var big = rnd() > 0.88;
      ctx.fillStyle = big ? '#fff3b0' : 'rgba(233,220,255,' + (0.4 + rnd() * 0.5) + ')';
      var x = rnd() * CELL, y = rnd() * CELL, r = big ? 2.2 : 0.6 + rnd();
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = '#fff3b0';
    ctx.beginPath(); ctx.arc(92, 30, 12, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#1a0d2a';
    ctx.beginPath(); ctx.arc(98, 26, 11, 0, Math.PI * 2); ctx.fill();
  });

  // a crescent moon and stars on a robe
  painter('tee_moon', function (ctx) {
    ctx.fillStyle = '#fff3b0';
    ctx.beginPath(); ctx.arc(64, 58, 30, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#3a1f5a';
    ctx.beginPath(); ctx.arc(78, 50, 28, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#c9ccd8';
    [[30, 24, 5], [100, 92, 4], [40, 100, 3], [96, 18, 3], [22, 70, 3]].forEach(function (st) {
      ctx.beginPath();
      for (var k = 0; k < 10; k++) {
        var a = k * Math.PI / 5 - Math.PI / 2, r = k % 2 ? st[2] * 0.45 : st[2];
        ctx.lineTo(st[0] + Math.cos(a) * r * 2, st[1] + Math.sin(a) * r * 2);
      }
      ctx.closePath(); ctx.fill();
    });
  });

  // a witch's stockings: purple and black, round and round
  painter('witch_stripes', function (ctx) {
    for (var y = 0; y < CELL; y += 16) {
      ctx.fillStyle = '#4a2470'; ctx.fillRect(0, y, CELL, 8);
      ctx.fillStyle = '#16101e'; ctx.fillRect(0, y + 8, CELL, 8);
    }
  });

  painter('stencil_hw23', stencil({ top: 'WITCHING', bottom: 'HOUR  2023', icon: 'cauldron',
                                    ink: 'rgba(178,107,255,0.92)', glow: '#b26bff',
                                    font: 'Georgia, serif', frame: 'round' }));

  // slate roof shingles: fish-scale rows, each tile a slightly different slate
  painter('shingles', function (ctx) {
    var rnd = scatter(97);
    ctx.fillStyle = '#211c27'; ctx.fillRect(0, 0, CELL, CELL);
    for (var row = 0; row < 9; row++) {
      var y = row * 16 - 4, off = row % 2 ? 8 : 0;
      for (var x = -16 + off; x < CELL + 16; x += 16) {
        var v = 52 + Math.floor(rnd() * 22);
        ctx.fillStyle = 'rgb(' + v + ',' + (v - 6) + ',' + (v + 10) + ')';
        ctx.beginPath();
        ctx.moveTo(x, y); ctx.lineTo(x + 16, y); ctx.lineTo(x + 16, y + 12);
        ctx.arc(x + 8, y + 12, 8, 0, Math.PI);
        ctx.closePath(); ctx.fill();
        ctx.strokeStyle = 'rgba(10,8,14,0.7)'; ctx.lineWidth = 1.2; ctx.stroke();
        ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.fillRect(x + 2, y + 2, 4, 9);
      }
    }
    // moss in the gaps
    ctx.fillStyle = 'rgba(96,120,70,0.35)';
    for (var k = 0; k < 12; k++) {
      ctx.beginPath(); ctx.arc(rnd() * CELL, rnd() * CELL, 1.5 + rnd() * 2.5, 0, Math.PI * 2); ctx.fill();
    }
  });

  // old soot-dark brick: staggered courses, crumbling mortar
  painter('bricks', function (ctx) {
    var rnd = scatter(101);
    ctx.fillStyle = '#6d6259'; ctx.fillRect(0, 0, CELL, CELL);
    for (var row = 0; row < 8; row++) {
      var off = row % 2 ? 16 : 0;
      for (var x = -32 + off; x < CELL; x += 32) {
        var r = 92 + Math.floor(rnd() * 40), g = 38 + Math.floor(rnd() * 18);
        ctx.fillStyle = 'rgb(' + r + ',' + g + ',' + (g - 6) + ')';
        ctx.fillRect(x + 2, row * 16 + 2, 28, 12);
        ctx.fillStyle = 'rgba(20,12,10,' + (0.15 + rnd() * 0.3) + ')';
        ctx.fillRect(x + 2, row * 16 + 2 + rnd() * 6, 28, 6);
      }
    }
    var soot = ctx.createLinearGradient(0, 0, 0, CELL);
    soot.addColorStop(0, 'rgba(10,8,8,0.55)'); soot.addColorStop(0.5, 'rgba(10,8,8,0)');
    ctx.fillStyle = soot; ctx.fillRect(0, 0, CELL, CELL);
  });

  // black mourning lace: a net of fine threads round little roses, on nothing
  painter('lace', function (ctx) {
    ctx.strokeStyle = 'rgba(132,116,142,0.85)'; ctx.lineWidth = 1;
    for (var d = -CELL; d < CELL * 2; d += 10) {
      ctx.beginPath(); ctx.moveTo(d, 0); ctx.lineTo(d + CELL, CELL); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(d, CELL); ctx.lineTo(d + CELL, 0); ctx.stroke();
    }
    ctx.lineWidth = 1.8; ctx.strokeStyle = 'rgba(176,160,186,0.95)';
    [[24, 24], [88, 24], [56, 64], [24, 104], [88, 104]].forEach(function (c) {
      for (var k = 0; k < 6; k++) {
        var a = k * Math.PI / 3;
        ctx.beginPath();
        ctx.ellipse(c[0] + Math.cos(a) * 7, c[1] + Math.sin(a) * 7, 6, 3.5, a, 0, Math.PI * 2);
        ctx.stroke();
      }
      ctx.beginPath(); ctx.arc(c[0], c[1], 3, 0, Math.PI * 2); ctx.stroke();
    });
    // a scalloped edge along the bottom
    ctx.beginPath();
    for (var x = 0; x < CELL; x += 12) ctx.arc(x + 6, CELL - 6, 6, Math.PI, 0);
    ctx.stroke();
  });

  // an ancestor in oils, whose eyes have been following you round the room
  painter('portrait', function (ctx) {
    var g = ctx.createRadialGradient(64, 54, 6, 64, 64, 80);
    g.addColorStop(0, '#4a3a2a'); g.addColorStop(1, '#120d0a');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    // coat and cravat
    ctx.fillStyle = '#17141c';
    ctx.beginPath(); ctx.moveTo(14, 128); ctx.quadraticCurveTo(22, 88, 64, 84);
    ctx.quadraticCurveTo(106, 88, 114, 128); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#e8e0cc';
    ctx.beginPath(); ctx.moveTo(56, 86); ctx.lineTo(72, 86); ctx.lineTo(64, 106); ctx.closePath(); ctx.fill();
    // a long pale face
    ctx.fillStyle = '#cdb79a';
    ctx.beginPath(); ctx.ellipse(64, 56, 20, 28, 0, 0, Math.PI * 2); ctx.fill();
    // hair and side whiskers
    ctx.fillStyle = '#3a2c22';
    ctx.beginPath(); ctx.ellipse(64, 32, 22, 10, 0, Math.PI, 0); ctx.fill();
    ctx.fillRect(43, 32, 6, 34); ctx.fillRect(79, 32, 6, 34);
    // the eyes: whites, and pupils turned to look straight out
    ctx.fillStyle = '#f2ead8';
    ctx.beginPath(); ctx.ellipse(56, 52, 5, 3, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(72, 52, 5, 3, 0, 0, Math.PI * 2); ctx.fill();
    ctx.shadowColor = '#ff3b3b'; ctx.shadowBlur = 5; ctx.fillStyle = '#7a0f0f';
    ctx.beginPath(); ctx.arc(56, 52, 2.2, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(72, 52, 2.2, 0, Math.PI * 2); ctx.fill();
    ctx.shadowBlur = 0;
    // a thin unsmiling mouth
    ctx.strokeStyle = '#6a4434'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(57, 70); ctx.lineTo(71, 70); ctx.stroke();
    // craquelure over the varnish
    ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 0.6;
    var rnd = scatter(103);
    for (var k = 0; k < 18; k++) {
      var x = rnd() * CELL, y = rnd() * CELL;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + rnd() * 14 - 7, y + rnd() * 14 - 7); ctx.stroke();
    }
  });

  // a smoking jacket's front: a quilted shawl collar and gold frogging
  painter('tee_frogging', function (ctx) {
    ctx.fillStyle = '#2a0a14';
    ctx.beginPath(); ctx.moveTo(30, 0); ctx.quadraticCurveTo(40, 60, 62, 92); ctx.lineTo(62, 0); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(98, 0); ctx.quadraticCurveTo(88, 60, 66, 92); ctx.lineTo(66, 0); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.lineWidth = 1;
    for (var q = 8; q < 90; q += 10) {
      ctx.beginPath(); ctx.moveTo(36, q); ctx.lineTo(60, q + 8); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(92, q); ctx.lineTo(68, q + 8); ctx.stroke();
    }
    ctx.strokeStyle = '#c9a227'; ctx.lineWidth = 3; ctx.lineCap = 'round';
    for (var k = 0; k < 4; k++) {
      var y = 52 + k * 17;
      ctx.beginPath(); ctx.moveTo(38, y); ctx.lineTo(90, y); ctx.stroke();
      ctx.beginPath(); ctx.arc(38, y, 4, Math.PI * 0.5, Math.PI * 1.5); ctx.stroke();
      ctx.beginPath(); ctx.arc(90, y, 4, -Math.PI * 0.5, Math.PI * 0.5); ctx.stroke();
      ctx.fillStyle = '#e8c24a';
      ctx.beginPath(); ctx.arc(64, y, 3.5, 0, Math.PI * 2); ctx.fill();
    }
  });

  // pinstripes: fine chalk lines, on nothing, all the way round
  painter('pinstripe', function (ctx) {
    ctx.fillStyle = 'rgba(220,214,200,0.55)';
    for (var x = 4; x < CELL; x += 16) ctx.fillRect(x, 0, 1.5, CELL);
  });

  painter('stencil_hw24', stencil({ top: 'WHISPER', bottom: 'MANOR  2024', icon: 'manor',
                                    ink: 'rgba(255,211,106,0.92)', glow: '#ffd36a',
                                    font: 'Georgia, serif', frame: 'box' }));

  // big-top canvas: broad red and cream stripes, a little weathered
  painter('bigtop_stripes', function (ctx) {
    var rnd = scatter(107);
    for (var x = 0; x < CELL; x += 32) {
      ctx.fillStyle = '#c4281c'; ctx.fillRect(x, 0, 16, CELL);
      ctx.fillStyle = '#f4ecd8'; ctx.fillRect(x + 16, 0, 16, CELL);
    }
    for (var k = 0; k < 60; k++) {
      ctx.fillStyle = 'rgba(40,10,10,' + (0.04 + rnd() * 0.08) + ')';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 1 + rnd() * 3, 4 + rnd() * 10);
    }
    ctx.fillStyle = 'rgba(0,0,0,0.12)';
    for (x = 15; x < CELL; x += 16) ctx.fillRect(x, 0, 1, CELL);
  });

  // a circus bill: a grinning clown, stars, and the show's name
  painter('bigtop_poster', function (ctx) {
    ctx.fillStyle = '#f0dcae'; ctx.fillRect(4, 4, 120, 120);
    ctx.strokeStyle = '#a8141e'; ctx.lineWidth = 5; ctx.strokeRect(7, 7, 114, 114);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#a8141e'; ctx.font = 'bold 15px Georgia, serif';
    ctx.fillText('BIG TOP', 64, 20);
    // the clown: white face, red nose, a smile too wide
    ctx.fillStyle = '#f6f2ee';
    ctx.beginPath(); ctx.arc(64, 62, 26, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#ff5a1a';
    ctx.beginPath(); ctx.arc(38, 54, 11, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(90, 54, 11, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#2f5fd0';
    [[54, 56], [74, 56]].forEach(function (e) {
      ctx.beginPath(); ctx.moveTo(e[0], e[1] - 10); ctx.lineTo(e[0] + 5, e[1]);
      ctx.lineTo(e[0], e[1] + 8); ctx.lineTo(e[0] - 5, e[1]); ctx.closePath(); ctx.fill();
    });
    ctx.fillStyle = '#16171b';
    ctx.beginPath(); ctx.arc(54, 56, 2.5, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(74, 56, 2.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#d8202a';
    ctx.beginPath(); ctx.arc(64, 64, 5, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(44, 70); ctx.quadraticCurveTo(64, 92, 84, 70);
    ctx.quadraticCurveTo(64, 82, 44, 70); ctx.fill();
    ctx.fillStyle = '#16171b'; ctx.font = 'bold 13px Georgia, serif';
    ctx.fillText('TERROR!', 64, 104);
    ctx.fillStyle = '#d9a520';
    [[18, 104], [110, 104], [20, 30], [108, 30]].forEach(function (st) {
      ctx.beginPath();
      for (var k = 0; k < 10; k++) {
        var a = k * Math.PI / 5 - Math.PI / 2, r = k % 2 ? 2.6 : 6;
        ctx.lineTo(st[0] + Math.cos(a) * r, st[1] + Math.sin(a) * r);
      }
      ctx.closePath(); ctx.fill();
    });
  });

  // an ADMIT ONE ticket: notched ends, a serial number, a red border
  painter('admit_one', function (ctx) {
    ctx.fillStyle = '#e8d6a8'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#a8141e'; ctx.lineWidth = 4; ctx.strokeRect(10, 14, 108, 100);
    ctx.setLineDash([3, 4]); ctx.lineWidth = 1.5; ctx.strokeRect(16, 20, 96, 88);
    ctx.setLineDash([]);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#a8141e';
    ctx.font = 'bold 22px Georgia, serif'; ctx.fillText('ADMIT', 64, 46);
    ctx.fillText('ONE', 64, 72);
    ctx.font = 'bold 10px Verdana, sans-serif'; ctx.fillStyle = '#3a2214';
    ctx.fillText('No 000013', 64, 96);
  });

  // harlequin diamonds: purple and black with gold seams, all the way round
  painter('harlequin', function (ctx) {
    ctx.fillStyle = '#16121a'; ctx.fillRect(0, 0, CELL, CELL);
    for (var row = -1; row < 5; row++) {
      for (var col = -1; col < 5; col++) {
        var cx = col * 32 + (row % 2 ? 16 : 0), cy = row * 32;
        ctx.fillStyle = (row + col) % 2 ? '#5a2a7a' : '#2a1238';
        ctx.beginPath(); ctx.moveTo(cx, cy - 16); ctx.lineTo(cx + 16, cy);
        ctx.lineTo(cx, cy + 16); ctx.lineTo(cx - 16, cy); ctx.closePath(); ctx.fill();
        ctx.strokeStyle = 'rgba(217,165,32,0.75)'; ctx.lineWidth = 1.2; ctx.stroke();
      }
    }
  });

  // the knife-thrower's target: red and cream wedges, an outline, a bullseye
  painter('knife_wheel', function (ctx) {
    for (var k = 0; k < 16; k++) {
      ctx.fillStyle = k % 2 ? '#c4281c' : '#f4ecd8';
      ctx.beginPath(); ctx.moveTo(64, 64);
      ctx.arc(64, 64, 64, k * Math.PI / 8, (k + 1) * Math.PI / 8); ctx.closePath(); ctx.fill();
    }
    // the painted assistant, arms and legs spread
    ctx.fillStyle = 'rgba(22,18,26,0.85)';
    ctx.beginPath(); ctx.arc(64, 30, 9, 0, Math.PI * 2); ctx.fill();
    ctx.fillRect(56, 40, 16, 34);
    ctx.lineWidth = 7; ctx.strokeStyle = 'rgba(22,18,26,0.85)'; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(58, 44); ctx.lineTo(34, 30); ctx.moveTo(70, 44); ctx.lineTo(94, 30);
    ctx.moveTo(60, 72); ctx.lineTo(44, 102); ctx.moveTo(68, 72); ctx.lineTo(84, 102); ctx.stroke();
    ctx.fillStyle = '#d9a520';
    ctx.beginPath(); ctx.arc(64, 64, 6, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#d9a520'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(64, 64, 61, 0, Math.PI * 2); ctx.stroke();
  });

  // a popcorn box: red and white stripes, a white band with the word on it
  painter('popcorn_stripes', function (ctx) {
    for (var x = 0; x < CELL; x += 21) {
      ctx.fillStyle = '#d8202a'; ctx.fillRect(x, 0, 11, CELL);
      ctx.fillStyle = '#fbf6ec'; ctx.fillRect(x + 11, 0, 10, CELL);
    }
    ctx.fillStyle = '#fbf6ec'; ctx.fillRect(0, 50, CELL, 28);
    ctx.fillStyle = '#ffd36a'; ctx.fillRect(0, 50, CELL, 3); ctx.fillRect(0, 75, CELL, 3);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillStyle = '#d8202a'; ctx.font = 'bold 17px Verdana, sans-serif';
    ctx.fillText('POPCORN', 64, 65);
  });

  // a ringmaster's front: white shirt, black lapels, a bow tie, gold buttons
  painter('tee_ringmaster', function (ctx) {
    ctx.fillStyle = '#f6f2ee';
    ctx.beginPath(); ctx.moveTo(46, 0); ctx.lineTo(82, 0); ctx.lineTo(72, 70); ctx.lineTo(56, 70);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#16121a';
    ctx.beginPath(); ctx.moveTo(30, 0); ctx.lineTo(46, 0); ctx.lineTo(58, 72); ctx.lineTo(40, 40);
    ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(98, 0); ctx.lineTo(82, 0); ctx.lineTo(70, 72); ctx.lineTo(88, 40);
    ctx.closePath(); ctx.fill();
    // bow tie
    ctx.beginPath(); ctx.moveTo(52, 8); ctx.lineTo(64, 14); ctx.lineTo(52, 20); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(76, 8); ctx.lineTo(64, 14); ctx.lineTo(76, 20); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#a8141e'; ctx.fillRect(61, 11, 6, 6);
    // two rows of gold buttons and the frogging between them
    for (var k = 0; k < 4; k++) {
      var y = 60 + k * 16;
      ctx.strokeStyle = '#d9a520'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(36, y); ctx.lineTo(92, y); ctx.stroke();
      ctx.fillStyle = '#f2c230';
      ctx.beginPath(); ctx.arc(36, y, 4, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(92, y, 4, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = '#16121a'; ctx.beginPath(); ctx.arc(64, 30, 2, 0, Math.PI * 2); ctx.arc(64, 42, 2, 0, Math.PI * 2); ctx.fill();
  });

  // the face drawn on a balloon by nobody: on nothing
  painter('balloon_grin', function (ctx) {
    ctx.strokeStyle = '#16171b'; ctx.fillStyle = '#16171b'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.arc(44, 46, 9, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(84, 46, 9, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#d8202a';
    ctx.beginPath(); ctx.arc(64, 66, 8, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(30, 76); ctx.quadraticCurveTo(64, 116, 98, 76); ctx.stroke();
    for (var x = 42; x <= 86; x += 11) {
      ctx.beginPath(); ctx.moveTo(x, 86 + (Math.abs(x - 64) < 12 ? 8 : 2)); ctx.lineTo(x, 96); ctx.stroke();
    }
  });

  painter('stencil_hw25', stencil({ top: 'BIG TOP', bottom: 'TERROR  2025', icon: 'circustent',
                                    ink: 'rgba(255,211,106,0.95)', glow: '#ff3b4e',
                                    font: 'Georgia, serif', frame: 'round' }));

  /* The rest of the Hallowed Harvest (2026): straw, flannel, patched denim,
     wicker and the harvest moon. */

  // plaited straw: rows of golden stalks, woven over and under
  painter('straw', function (ctx) {
    var rnd = scatter(109);
    ctx.fillStyle = '#c9a03a'; ctx.fillRect(0, 0, CELL, CELL);
    for (var row = 0; row < 16; row++) {
      for (var col = 0; col < 8; col++) {
        var x = col * 16 + (row % 2 ? 8 : 0), y = row * 8;
        var v = 190 + Math.floor(rnd() * 50);
        ctx.fillStyle = 'rgb(' + v + ',' + Math.floor(v * 0.8) + ',' + Math.floor(v * 0.36) + ')';
        ctx.fillRect(x + 1, y + 1, 14, 6);
        ctx.fillStyle = 'rgba(90,60,10,0.35)'; ctx.fillRect(x + 1, y + 6, 14, 1);
      }
    }
    ctx.strokeStyle = 'rgba(255,240,180,0.35)'; ctx.lineWidth = 1;
    for (var k = 0; k < 30; k++) {
      var sx = rnd() * CELL, sy = rnd() * CELL;
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + 6 + rnd() * 10, sy + rnd() * 2 - 1); ctx.stroke();
    }
  });

  // flannel: a rust and black plaid with an orange overcheck
  painter('flannel', function (ctx) {
    ctx.fillStyle = '#8a2a14'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(20,10,8,0.55)';
    for (var x = 0; x < CELL; x += 32) { ctx.fillRect(x, 0, 14, CELL); ctx.fillRect(0, x, CELL, 14); }
    ctx.fillStyle = 'rgba(255,140,26,0.55)';
    for (x = 22; x < CELL; x += 32) { ctx.fillRect(x, 0, 2, CELL); ctx.fillRect(0, x, CELL, 2); }
    ctx.fillStyle = 'rgba(255,255,255,0.05)';
    for (var y = 0; y < CELL; y += 2) ctx.fillRect(0, y, CELL, 1);
  });

  // dungarees: faded denim held together with patches and big stitches
  painter('patched_denim', function (ctx) {
    var rnd = scatter(113);
    ctx.fillStyle = '#4a5a7a'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.lineWidth = 1;
    for (var d = -CELL; d < CELL; d += 4) {
      ctx.beginPath(); ctx.moveTo(d, 0); ctx.lineTo(d + CELL, CELL); ctx.stroke();
    }
    [[14, 18, 30, 26, '#8a2a14'], [70, 60, 34, 30, '#6a5a3a'], [24, 92, 26, 24, '#3f6a2a']].forEach(function (pt) {
      ctx.save(); ctx.translate(pt[0] + pt[2] / 2, pt[1] + pt[3] / 2); ctx.rotate((rnd() - 0.5) * 0.4);
      ctx.fillStyle = pt[4]; ctx.fillRect(-pt[2] / 2, -pt[3] / 2, pt[2], pt[3]);
      ctx.strokeStyle = '#f4ecd8'; ctx.lineWidth = 2; ctx.setLineDash([4, 3]);
      ctx.strokeRect(-pt[2] / 2 + 3, -pt[3] / 2 + 3, pt[2] - 6, pt[3] - 6);
      ctx.setLineDash([]); ctx.restore();
    });
    ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.fillRect(50, 0, 20, CELL);
  });

  // a scarecrow's shirt front: straw at the collar, a patch over the heart
  painter('tee_scarecrow', function (ctx) {
    ctx.strokeStyle = '#e8c45a'; ctx.lineWidth = 3; ctx.lineCap = 'round';
    for (var k = 0; k < 13; k++) {
      var x = 34 + k * 5;
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + (k % 3 - 1) * 4, 10 + (k % 4) * 4); ctx.stroke();
    }
    ctx.fillStyle = '#6a5a3a'; ctx.fillRect(30, 40, 30, 28);
    ctx.strokeStyle = '#16121a'; ctx.lineWidth = 2;
    for (var s = 0; s < 4; s++) {
      ctx.beginPath(); ctx.moveTo(28, 44 + s * 7); ctx.lineTo(34, 46 + s * 7); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(56, 44 + s * 7); ctx.lineTo(62, 46 + s * 7); ctx.stroke();
    }
    // buttons that do not match
    ctx.fillStyle = '#d9b44a'; ctx.beginPath(); ctx.arc(64, 70, 4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#3f6a2a'; ctx.beginPath(); ctx.arc(64, 90, 4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#c4281c'; ctx.beginPath(); ctx.arc(64, 110, 4, 0, Math.PI * 2); ctx.fill();
  });

  // wicker: a basket weave in two browns
  painter('wicker', function (ctx) {
    ctx.fillStyle = '#5a3a1a'; ctx.fillRect(0, 0, CELL, CELL);
    for (var row = 0; row < 8; row++) {
      for (var col = 0; col < 8; col++) {
        var x = col * 16, y = row * 16, across = (row + col) % 2;
        for (var k = 0; k < 3; k++) {
          ctx.fillStyle = k % 2 ? '#b8844a' : '#c99a5a';
          if (across) ctx.fillRect(x + 1, y + 1 + k * 5, 14, 4);
          else ctx.fillRect(x + 1 + k * 5, y + 1, 4, 14);
        }
      }
    }
  });

  // the harvest moon: a glowing orange face with its seas and craters
  painter('harvest_moon', function (ctx) {
    var g = ctx.createRadialGradient(54, 50, 10, 64, 64, 66);
    g.addColorStop(0, '#ffd08a'); g.addColorStop(0.7, '#ff9a3a'); g.addColorStop(1, '#e8701a');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(170,70,10,0.35)';
    [[44, 46, 16], [78, 70, 20], [56, 92, 10], [92, 38, 9], [30, 78, 8]].forEach(function (c) {
      ctx.beginPath(); ctx.arc(c[0], c[1], c[2], 0, Math.PI * 2); ctx.fill();
    });
    ctx.strokeStyle = 'rgba(255,230,180,0.35)'; ctx.lineWidth = 1.5;
    [[44, 46, 16], [78, 70, 20]].forEach(function (c) {
      ctx.beginPath(); ctx.arc(c[0] - 1, c[1] - 1, c[2], Math.PI * 0.9, Math.PI * 1.6); ctx.stroke();
    });
  });

  /* ----------------------------------------------------------- St. Patrick's
     The decals of the St. Patrick's crates, 2022 to 2026. */

  // a shamrock: three heart leaves round a centre and a curling stem
  function spShamrock(ctx, x, y, s, fill, rot) {
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot || 0); ctx.fillStyle = fill;
    [0, 2.1, -2.1].forEach(function (a) {
      ctx.save(); ctx.rotate(a); ctx.translate(0, -s * 0.48);
      ctx.beginPath(); ctx.moveTo(0, s * 0.42);
      ctx.bezierCurveTo(-s * 0.62, -s * 0.02, -s * 0.30, -s * 0.52, 0, -s * 0.20);
      ctx.bezierCurveTo(s * 0.30, -s * 0.52, s * 0.62, -s * 0.02, 0, s * 0.42); ctx.fill();
      ctx.restore();
    });
    ctx.strokeStyle = fill; ctx.lineWidth = Math.max(1, s * 0.12); ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(s * 0.05, s * 0.55, s * 0.32, s * 0.85);
    ctx.stroke();
    ctx.restore();
  }

  // ---- 2022: Lucky Lep's Lockbox

  // a cobbler's brogue: oiled leather, a stitched seam and rows of punched
  // holes sweeping round in a wingtip
  painter('sp_brogue', function (ctx) {
    var rnd = scatter(223);
    for (var i = 0; i < 320; i++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.13)' : 'rgba(255,255,255,0.07)';
      ctx.beginPath(); ctx.arc(rnd() * CELL, rnd() * CELL, 1 + rnd() * 2.5, 0, Math.PI * 2); ctx.fill();
    }
    function holes(path, n, big) {
      for (var k = 0; k <= n; k++) {
        var q = path(k / n);
        ctx.fillStyle = 'rgba(255,255,255,0.16)';
        ctx.beginPath(); ctx.arc(q[0] + 0.6, q[1] + 0.6, big ? 3.2 : 2.2, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = 'rgba(8,14,8,0.70)';
        ctx.beginPath(); ctx.arc(q[0], q[1], big ? 2.4 : 1.5, 0, Math.PI * 2); ctx.fill();
      }
    }
    // the wingtip: a W of punched holes, twice over
    [0, 9].forEach(function (off) {
      holes(function (t) {
        var x = 6 + t * 116;
        return [x, 58 + off + Math.abs(Math.sin(t * Math.PI * 2)) * -34];
      }, 26, off === 0);
    });
    // stitched seams top and bottom
    ctx.strokeStyle = 'rgba(232,216,170,0.55)'; ctx.lineWidth = 1.6;
    ctx.setLineDash([5, 4]);
    [8, 118].forEach(function (y) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(CELL, y); ctx.stroke(); });
    ctx.setLineDash([]);
    // the medallion
    for (var r = 0; r < 3; r++) {
      for (var a = 0; a < 10 + r * 6; a++) {
        var ang = a / (10 + r * 6) * Math.PI * 2;
        ctx.fillStyle = 'rgba(8,14,8,0.65)';
        ctx.beginPath(); ctx.arc(64 + Math.cos(ang) * (5 + r * 7), 92 + Math.sin(ang) * (5 + r * 7), 1.5, 0, Math.PI * 2);
        ctx.fill();
      }
    }
  });

  // a gold coin, struck with a shamrock and a beaded rim
  painter('sp_coin', function (ctx) {
    var g = ctx.createRadialGradient(50, 46, 6, 64, 64, 64);
    g.addColorStop(0, '#fff3b0'); g.addColorStop(0.55, '#f2c230'); g.addColorStop(1, '#b8860b');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = 'rgba(120,80,10,0.8)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(64, 64, 54, 0, Math.PI * 2); ctx.stroke();
    for (var k = 0; k < 36; k++) {
      var a = k / 36 * Math.PI * 2;
      ctx.fillStyle = 'rgba(255,243,176,0.9)';
      ctx.beginPath(); ctx.arc(64 + Math.cos(a) * 47, 64 + Math.sin(a) * 47, 2.2, 0, Math.PI * 2); ctx.fill();
    }
    spShamrock(ctx, 66, 66, 40, 'rgba(140,96,10,0.55)');
    spShamrock(ctx, 64, 63, 40, '#ffe58a');
  });

  // Lep's waistcoat: a white shirt-front, a green bow, a gold-buttoned
  // waistcoat buttoned to the throat and a shamrock in the buttonhole
  painter('sp_tee_waistcoat', function (ctx) {
    ctx.fillStyle = '#f4f1e6';
    ctx.beginPath(); ctx.moveTo(44, 0); ctx.lineTo(84, 0); ctx.lineTo(64, 44); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#c99a2a';
    ctx.beginPath(); ctx.moveTo(40, 0); ctx.lineTo(62, 46); ctx.lineTo(62, 128); ctx.lineTo(28, 128);
    ctx.lineTo(24, 20); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(88, 0); ctx.lineTo(66, 46); ctx.lineTo(66, 128); ctx.lineTo(100, 128);
    ctx.lineTo(104, 20); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(90,60,10,0.5)'; ctx.lineWidth = 1;
    for (var y = 6; y < 128; y += 7) {
      ctx.beginPath(); ctx.moveTo(26, y); ctx.lineTo(62, y + 4); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(102, y); ctx.lineTo(66, y + 4); ctx.stroke();
    }
    ctx.fillStyle = '#1f6b34';
    ctx.beginPath(); ctx.moveTo(64, 12); ctx.lineTo(48, 4); ctx.lineTo(48, 20); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(64, 12); ctx.lineTo(80, 4); ctx.lineTo(80, 20); ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.arc(64, 12, 4, 0, Math.PI * 2); ctx.fill();
    for (var b = 0; b < 4; b++) {
      ctx.fillStyle = '#7a5a10';
      ctx.beginPath(); ctx.arc(65, 59 + b * 17, 5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#ffd34a';
      ctx.beginPath(); ctx.arc(64, 58 + b * 17, 4.5, 0, Math.PI * 2); ctx.fill();
    }
    ctx.strokeStyle = '#3a2a10'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(30, 96); ctx.lineTo(50, 96); ctx.moveTo(78, 96); ctx.lineTo(98, 96); ctx.stroke();
    spShamrock(ctx, 92, 40, 18, '#4fc46e');
  });

  painter('stencil_sp22', stencil({ top: "LUCKY LEP'S", bottom: 'LOCKBOX  2022', icon: 'shamrock',
                                    ink: 'rgba(255,211,74,0.94)', font: 'Georgia, serif',
                                    frame: 'box', size: 16 }));

  // ---- 2023: Rainbow's End
  var SP_RAINBOW = ['#ff4a5a', '#ff9a3a', '#ffe14a', '#4fd06a', '#3a9cff', '#6a5ad8', '#b25ae8'];

  // seven bands, red at the top: across a rainbow's width, round a sash
  painter('sp_rainbow', function (ctx) {
    var h = CELL / SP_RAINBOW.length;
    SP_RAINBOW.forEach(function (c, i) {
      ctx.fillStyle = c; ctx.fillRect(0, Math.floor(i * h), CELL, Math.ceil(h) + 1);
      ctx.fillStyle = 'rgba(255,255,255,0.22)'; ctx.fillRect(0, Math.floor(i * h), CELL, 2);
    });
  });

  // the same bands standing up, for gores and capes
  painter('sp_rainbow_gores', function (ctx) {
    var w = CELL / 6;
    SP_RAINBOW.slice(0, 6).forEach(function (c, i) {
      ctx.fillStyle = c; ctx.fillRect(Math.floor(i * w), 0, Math.ceil(w) + 1, CELL);
      ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(Math.floor(i * w), 0, 2, CELL);
    });
  });

  // a heap of gold: overlapping coins, every one catching the light
  painter('sp_coins', function (ctx) {
    var rnd = scatter(311);
    ctx.fillStyle = '#c99a1a'; ctx.fillRect(0, 0, CELL, CELL);
    for (var i = 0; i < 70; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 7 + rnd() * 6, squash = 0.45 + rnd() * 0.55;
      around(ctx, x, y, function (g) {
        g.save(); g.scale(1, squash);
        var grd = g.createRadialGradient(-r * 0.3, -r * 0.3, 1, 0, 0, r);
        grd.addColorStop(0, '#fff3b0'); grd.addColorStop(0.6, '#f2c230'); grd.addColorStop(1, '#a8780a');
        g.fillStyle = grd; g.beginPath(); g.arc(0, 0, r, 0, Math.PI * 2); g.fill();
        g.strokeStyle = 'rgba(110,70,0,0.6)'; g.lineWidth = 1.2;
        g.beginPath(); g.arc(0, 0, r * 0.72, 0, Math.PI * 2); g.stroke();
        g.restore();
      });
    }
  });

  // a rainbow jumper: knitted bands, and a pot of gold on the chest
  painter('sp_tee_rainbow', function (ctx) {
    var h = CELL / 8;
    SP_RAINBOW.concat(['#ff4a5a']).forEach(function (c, i) {
      ctx.fillStyle = c; ctx.fillRect(0, i * h, CELL, h + 1);
    });
    ctx.lineCap = 'round';
    for (var row = 0; row < 16; row++) {
      ctx.strokeStyle = 'rgba(0,0,0,0.12)'; ctx.lineWidth = 2.5;
      for (var col = -1; col < 17; col++) {
        var x = col * 8 + (row % 2 ? 4 : 0), y = row * 8 + 4;
        ctx.beginPath(); ctx.moveTo(x, y - 3); ctx.lineTo(x + 4, y + 2); ctx.lineTo(x + 8, y - 3); ctx.stroke();
      }
    }
    ctx.fillStyle = '#f4f6f8'; ctx.beginPath(); ctx.arc(64, 70, 30, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#1e1e24';
    ctx.beginPath(); ctx.ellipse(64, 80, 20, 15, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillRect(46, 64, 36, 6);
    ctx.fillStyle = '#ffd34a';
    [[54, 62], [64, 58], [74, 62], [59, 55], [69, 55]].forEach(function (q) {
      ctx.beginPath(); ctx.arc(q[0], q[1], 5.5, 0, Math.PI * 2); ctx.fill();
    });
  });

  painter('stencil_sp23', stencil({ top: "RAINBOW'S", bottom: 'END  2023', icon: 'rainbow', colour: true,
                                    ink: 'rgba(255,225,74,0.95)', glow: '#ffe14a',
                                    font: 'Georgia, serif', frame: 'round' }));
  /* -- 2024 Blarney Hoard: old stone, moss, Celtic gold and knotwork */

  // a triskele: three spirals running out of one centre
  function triskele(ctx, cx, cy, r, w) {
    ctx.lineWidth = w; ctx.lineCap = 'round';
    for (var arm = 0; arm < 3; arm++) {
      var base = arm * Math.PI * 2 / 3;
      ctx.beginPath();
      for (var t = 0; t <= 1.0001; t += 0.02) {
        var a = base + t * Math.PI * 2.6, rr = r * (0.12 + t * 0.5);
        var ox = cx + Math.cos(base) * r * 0.42, oy = cy + Math.sin(base) * r * 0.42;
        var x = ox + Math.cos(a + Math.PI) * rr * 0.9, y = oy + Math.sin(a + Math.PI) * rr * 0.9;
        if (t === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
  }

  // old stone: grey granite, flecked, with pale lichen rosettes
  painter('sp_stone', function (ctx) {
    var rnd = scatter(401);
    for (var i = 0; i < 700; i++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.14)' : 'rgba(255,255,255,0.10)';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 1 + rnd() * 2, 1 + rnd() * 2);
    }
    for (var k = 0; k < 9; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 4 + rnd() * 9;
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(210,214,160,0.45)' : 'rgba(170,190,120,0.40)';
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(0,0,0,0.10)';
      ctx.beginPath(); ctx.arc(x + 1, y + 1, r * 0.5, 0, Math.PI * 2); ctx.fill();
    }
    ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(10, 90); ctx.lineTo(40, 70); ctx.lineTo(52, 84); ctx.stroke();
  });

  // moss: a deep green pile, lighter tips catching the light
  painter('sp_moss', function (ctx) {
    var rnd = scatter(409);
    for (var i = 0; i < 520; i++) {
      ctx.fillStyle = rnd() > 0.55 ? 'rgba(200,240,120,0.30)' : 'rgba(0,30,0,0.25)';
      var x = rnd() * CELL, y = rnd() * CELL;
      ctx.beginPath(); ctx.arc(x, y, 1 + rnd() * 2.2, 0, Math.PI * 2); ctx.fill();
    }
  });

  // ogham: a stem line with groups of strokes across and beside it
  painter('sp_ogham', function (ctx) {
    ctx.strokeStyle = 'rgba(30,32,28,0.75)'; ctx.lineWidth = 4; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(64, 4); ctx.lineTo(64, 124); ctx.stroke();
    var groups = [[1, -1], [3, 1], [2, 0], [4, -1], [1, 1], [5, 0], [2, -1], [3, 1]];
    var y = 10;
    groups.forEach(function (g) {
      for (var n = 0; n < g[0]; n++) {
        var x0 = g[1] < 0 ? 40 : (g[1] > 0 ? 64 : 46), x1 = g[1] < 0 ? 64 : (g[1] > 0 ? 88 : 82);
        ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y + (g[1] === 0 ? -4 : 0)); ctx.stroke();
        y += 4;
      }
      y += 6;
    });
    ctx.strokeStyle = 'rgba(255,255,255,0.18)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(66, 4); ctx.lineTo(66, 124); ctx.stroke();
  });

  // the triple spiral cut into stone (and struck in bronze), on its own
  painter('sp_triskele', function (ctx) {
    ctx.strokeStyle = 'rgba(30,32,28,0.70)';
    triskele(ctx, 65, 67, 56, 7);
    ctx.strokeStyle = 'rgba(232,178,58,0.85)';
    triskele(ctx, 64, 64, 56, 4);
  });

  // gold knotwork: an interlaced band running round
  painter('sp_knotband', function (ctx) {
    ctx.fillStyle = 'rgba(120,70,10,0.35)'; ctx.fillRect(0, 0, CELL, CELL);
    for (var pass = 0; pass < 2; pass++) {
      ctx.strokeStyle = pass ? 'rgba(255,236,160,0.9)' : 'rgba(80,46,6,0.9)';
      ctx.lineWidth = pass ? 4 : 8;
      for (var k = -1; k < 5; k++) {
        var x = k * 32;
        ctx.beginPath(); ctx.moveTo(x, 24);
        ctx.bezierCurveTo(x + 16, 24, x + 16, 104, x + 32, 104);
        ctx.stroke();
        ctx.beginPath(); ctx.moveTo(x, 104);
        ctx.bezierCurveTo(x + 16, 104, x + 16, 24, x + 32, 24);
        ctx.stroke();
      }
    }
    ctx.fillStyle = 'rgba(255,236,160,0.7)'; ctx.fillRect(0, 4, CELL, 4); ctx.fillRect(0, CELL - 8, CELL, 4);
  });

  // a twisted rope of gold
  painter('sp_twist', function (ctx) {
    ctx.save(); ctx.translate(64, 64); ctx.rotate(0.7); ctx.translate(-64, -64);
    for (var x = -CELL; x < CELL * 2; x += 12) {
      ctx.fillStyle = 'rgba(120,70,10,0.45)'; ctx.fillRect(x, -CELL, 5, CELL * 3);
      ctx.fillStyle = 'rgba(255,248,200,0.45)'; ctx.fillRect(x + 6, -CELL, 3, CELL * 3);
    }
    ctx.restore();
  });

  // a lipstick kiss, planted right on the stone
  painter('sp_kiss', function (ctx) {
    ctx.fillStyle = 'rgba(208,24,48,0.88)';
    ctx.beginPath();
    ctx.moveTo(20, 64); ctx.bezierCurveTo(34, 36, 56, 40, 64, 52);
    ctx.bezierCurveTo(72, 40, 94, 36, 108, 64);
    ctx.bezierCurveTo(90, 66, 70, 66, 64, 62); ctx.bezierCurveTo(58, 66, 38, 66, 20, 64);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(22, 68); ctx.bezierCurveTo(40, 72, 88, 72, 106, 68);
    ctx.bezierCurveTo(92, 98, 36, 98, 22, 68); ctx.fill();
    ctx.strokeStyle = 'rgba(120,0,20,0.45)'; ctx.lineWidth = 1.2;
    for (var x = 30; x < 100; x += 7) {
      ctx.beginPath(); ctx.moveTo(x, 72); ctx.lineTo(x + 2, 88); ctx.stroke();
    }
  });

  // Donegal tweed: a herringbone with flecks of colour through it
  painter('sp_tweed', function (ctx) {
    var rnd = scatter(419);
    for (var col = 0; col < 16; col++) {
      for (var row = 0; row < 32; row++) {
        ctx.fillStyle = (row + col) % 2 ? 'rgba(0,0,0,0.16)' : 'rgba(255,255,255,0.10)';
        ctx.save(); ctx.translate(col * 8 + 4, row * 4 + 2); ctx.rotate(col % 2 ? 0.6 : -0.6);
        ctx.fillRect(-4, -1, 8, 2); ctx.restore();
      }
    }
    var flecks = ['#d0281c', '#2f8a3a', '#e8b23a', '#3a6ad6'];
    for (var k = 0; k < 60; k++) {
      ctx.fillStyle = flecks[k % 4]; ctx.fillRect(rnd() * CELL, rnd() * CELL, 2, 2);
    }
  });

  // a toadstool cap: white spots on red
  painter('sp_toadstool', function (ctx) {
    var rnd = scatter(421);
    ctx.fillStyle = '#f8f4ea';
    for (var k = 0; k < 14; k++) {
      ctx.beginPath(); ctx.arc(rnd() * CELL, rnd() * CELL, 4 + rnd() * 6, 0, Math.PI * 2); ctx.fill();
    }
  });

  // hammered bronze: dimples and a spiral chased into it
  painter('sp_bronze', function (ctx) {
    var rnd = scatter(431);
    for (var k = 0; k < 120; k++) {
      var x = rnd() * CELL, y = rnd() * CELL;
      ctx.fillStyle = 'rgba(255,230,180,0.14)';
      ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(60,30,0,0.14)';
      ctx.beginPath(); ctx.arc(x + 1.5, y + 1.5, 2, 0, Math.PI * 2); ctx.fill();
    }
    ctx.strokeStyle = 'rgba(70,40,10,0.45)';
    triskele(ctx, 64, 64, 40, 3);
  });

  // a round shield's face: rings of rivets round the triple spiral
  painter('sp_shield', function (ctx) {
    var g = ctx.createRadialGradient(56, 52, 10, 64, 64, 64);
    g.addColorStop(0, '#e0a860'); g.addColorStop(1, '#8a5a24');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(64, 64, 64, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(70,40,10,0.6)'; ctx.lineWidth = 3;
    [58, 46].forEach(function (r) { ctx.beginPath(); ctx.arc(64, 64, r, 0, Math.PI * 2); ctx.stroke(); });
    ctx.fillStyle = '#e8b23a';
    for (var k = 0; k < 24; k++) {
      var a = k * Math.PI / 12;
      ctx.beginPath(); ctx.arc(64 + Math.cos(a) * 52, 64 + Math.sin(a) * 52, 2.4, 0, Math.PI * 2); ctx.fill();
    }
    ctx.strokeStyle = 'rgba(70,40,10,0.7)'; triskele(ctx, 65, 66, 40, 6);
    ctx.strokeStyle = '#f2cf6a'; triskele(ctx, 64, 64, 40, 3);
  });

  // a snail's shell: a spiral, brown on cream
  painter('sp_snail', function (ctx) {
    ctx.fillStyle = '#e8d8b0'; ctx.beginPath(); ctx.arc(64, 64, 60, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#7a4a1e'; ctx.lineWidth = 8; ctx.lineCap = 'round';
    ctx.beginPath();
    for (var t = 0; t <= 1.0001; t += 0.01) {
      var a = t * Math.PI * 6, r = 4 + t * 52;
      ctx.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r);
    }
    ctx.stroke();
  });

  // fish scales, silver
  painter('sp_scales', function (ctx) {
    for (var row = 0; row < 16; row++) {
      for (var col = 0; col < 12; col++) {
        var x = col * 12 + (row % 2 ? 6 : 0), y = row * 8;
        ctx.strokeStyle = 'rgba(60,70,90,0.35)'; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.arc(x, y, 6, 0, Math.PI); ctx.stroke();
      }
    }
    ctx.fillStyle = 'rgba(240,160,128,0.35)'; ctx.fillRect(0, 56, CELL, 18);
  });

  // a tunic's front: a gold knotwork collar, a torc at the throat
  painter('sp_tee_knot', function (ctx) {
    ctx.strokeStyle = 'rgba(80,46,6,0.9)'; ctx.lineWidth = 10;
    ctx.beginPath(); ctx.moveTo(26, 0); ctx.quadraticCurveTo(64, 60, 102, 0); ctx.stroke();
    ctx.strokeStyle = '#e8b23a'; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(26, 0); ctx.quadraticCurveTo(64, 60, 102, 0); ctx.stroke();
    ctx.strokeStyle = 'rgba(80,46,6,0.9)'; ctx.lineWidth = 1.5;
    for (var k = 0; k < 9; k++) {
      var t = (k + 0.5) / 9, x = 26 + 76 * t, y = 60 * 2 * t * (1 - t);
      ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.strokeStyle = '#ffd34a'; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.arc(64, 12, 22, 0.25 * Math.PI, 0.75 * Math.PI, true); ctx.stroke();
    ctx.fillStyle = '#ffd34a';
    ctx.beginPath(); ctx.arc(50, 28, 5, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(78, 28, 5, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(232,178,58,0.6)'; triskele(ctx, 64, 80, 22, 3);
  });

  // linen: a soft plain weave
  painter('sp_linen', function (ctx) {
    var rnd = scatter(433);
    for (var y = 0; y < CELL; y += 3) {
      ctx.fillStyle = 'rgba(255,255,255,' + (0.04 + rnd() * 0.05) + ')'; ctx.fillRect(0, y, CELL, 1);
    }
    for (var x = 0; x < CELL; x += 3) {
      ctx.fillStyle = 'rgba(0,0,0,' + (0.04 + rnd() * 0.05) + ')'; ctx.fillRect(x, 0, 1, CELL);
    }
  });

  // a kilt's pleats: deep folds in saffron wool
  painter('sp_pleats', function (ctx) {
    for (var x = 0; x < CELL; x += 16) {
      var g = ctx.createLinearGradient(x, 0, x + 16, 0);
      g.addColorStop(0, 'rgba(255,255,255,0.16)'); g.addColorStop(0.7, 'rgba(0,0,0,0.05)');
      g.addColorStop(1, 'rgba(0,0,0,0.30)');
      ctx.fillStyle = g; ctx.fillRect(x, 0, 16, CELL);
    }
  });

  painter('stencil_sp24', stencil({ top: 'BLARNEY', bottom: 'HOARD  2024', icon: 'horseshoe',
                                    ink: 'rgba(232,178,58,0.95)', glow: '#9aff6a',
                                    font: 'Georgia, serif', frame: 'round' }));

  /* -- 2025 Emerald Jamboree: a fiddle case, a bodhrán, Aran knit and a crios */

  // an old case's leather: scuffed dark green, travel stickers slapped on
  painter('sp_casestickers', function (ctx) {
    var rnd = scatter(443);
    for (var i = 0; i < 300; i++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.18)' : 'rgba(255,255,255,0.06)';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 2, 2);
    }
    var stickers = [['#ffd34a', 'GALWAY', 18, 30, -0.2], ['#f4f0e0', 'CÉILÍ', 86, 40, 0.15],
                    ['#d0281c', 'CORK', 30, 92, 0.1], ['#4fc46e', '♣', 96, 98, -0.1]];
    stickers.forEach(function (s) {
      ctx.save(); ctx.translate(s[2], s[3]); ctx.rotate(s[4]);
      ctx.fillStyle = s[0]; ctx.beginPath(); ctx.ellipse(0, 0, 22, 13, 0, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(0,0,0,0.35)'; ctx.lineWidth = 1.5; ctx.stroke();
      ctx.fillStyle = s[0] === '#d0281c' ? '#ffffff' : '#1a3a24';
      ctx.font = 'bold 10px Verdana, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(s[1], 0, 1);
      ctx.restore();
    });
  });

  // the lid's big stickers: a shamrock, DUBLIN, a fiddle and a pint of milk
  painter('sp_stickers', function (ctx) {
    ctx.save(); ctx.translate(40, 44); ctx.rotate(-0.15);
    ctx.fillStyle = '#f4f0e0'; ctx.fillRect(-32, -16, 64, 32);
    ctx.strokeStyle = '#1f6b34'; ctx.lineWidth = 3; ctx.strokeRect(-29, -13, 58, 26);
    ctx.fillStyle = '#1f6b34'; ctx.font = 'bold 13px Georgia, serif'; ctx.textAlign = 'center';
    ctx.textBaseline = 'middle'; ctx.fillText('DUBLIN', 0, 1); ctx.restore();
    ctx.save(); ctx.translate(92, 84); ctx.rotate(0.2);
    ctx.fillStyle = '#ffd34a'; ctx.beginPath(); ctx.arc(0, 0, 24, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#1f6b34';
    [[0, -8], [-8, 2], [8, 2]].forEach(function (q) { ctx.beginPath(); ctx.arc(q[0], q[1], 8, 0, Math.PI * 2); ctx.fill(); });
    ctx.fillRect(-1.5, 6, 3, 12); ctx.restore();
    ctx.save(); ctx.translate(34, 98); ctx.rotate(0.1);
    ctx.fillStyle = '#d0281c'; ctx.fillRect(-26, -12, 52, 24);
    ctx.fillStyle = '#ffffff'; ctx.font = 'bold 11px Verdana, sans-serif'; ctx.textAlign = 'center';
    ctx.textBaseline = 'middle'; ctx.fillText('JAMBOREE', 0, 1); ctx.restore();
  });

  // a bodhrán's goatskin: a knot painted in green and gold
  painter('sp_bodhran', function (ctx) {
    var g = ctx.createRadialGradient(56, 54, 6, 64, 64, 64);
    g.addColorStop(0, 'rgba(255,250,235,0.0)'); g.addColorStop(1, 'rgba(120,90,50,0.35)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(64, 64, 64, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#1f6b34'; triskele(ctx, 64, 64, 46, 8);
    ctx.strokeStyle = '#e8b23a'; triskele(ctx, 64, 64, 46, 3);
    ctx.strokeStyle = 'rgba(31,107,52,0.8)'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(64, 64, 56, 0, Math.PI * 2); ctx.stroke();
  });

  // a drum's frame: steamed ash, the tacks round the rim
  painter('sp_drumframe', function (ctx) {
    ctx.strokeStyle = 'rgba(90,60,20,0.25)'; ctx.lineWidth = 1;
    for (var y = 6; y < CELL; y += 7) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.bezierCurveTo(40, y + 3, 90, y - 3, CELL, y); ctx.stroke();
    }
    ctx.fillStyle = '#5a4a3a';
    for (var x = 4; x < CELL; x += 12) { ctx.beginPath(); ctx.arc(x, 14, 2.5, 0, Math.PI * 2); ctx.fill(); }
  });

  // a fiddle's front: the two f-holes, purfling round the edge
  painter('sp_fholes', function (ctx) {
    ctx.fillStyle = 'rgba(20,10,6,0.9)';
    [[38, 1], [90, -1]].forEach(function (f) {
      ctx.save(); ctx.translate(f[0], 64); ctx.scale(f[1], 1);
      ctx.beginPath(); ctx.moveTo(-2, -34); ctx.bezierCurveTo(6, -18, -6, 18, 2, 34);
      ctx.lineTo(5, 34); ctx.bezierCurveTo(-2, 18, 10, -18, 1, -34); ctx.closePath(); ctx.fill();
      ctx.beginPath(); ctx.arc(0, -36, 3, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(4, 36, 3, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    });
  });

  // varnished maple: a flame figure under amber
  painter('sp_fiddlewood', function (ctx) {
    var g = ctx.createLinearGradient(0, 0, CELL, 0);
    g.addColorStop(0, 'rgba(255,170,90,0.20)'); g.addColorStop(0.5, 'rgba(255,220,150,0.10)');
    g.addColorStop(1, 'rgba(80,20,0,0.25)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    for (var y = 0; y < CELL; y += 6) {
      ctx.fillStyle = (y / 6) % 2 ? 'rgba(255,220,160,0.10)' : 'rgba(60,20,0,0.12)';
      ctx.fillRect(0, y, CELL, 3);
    }
  });

  // Aran knit: cables twisting up between columns of moss stitch
  painter('sp_aran', function (ctx) {
    var rnd = scatter(449);
    for (var i = 0; i < 400; i++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.10)' : 'rgba(255,255,255,0.12)';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 2, 2);
    }
    for (var x = 16; x < CELL; x += 32) {
      for (var y = 0; y < CELL; y += 16) {
        ctx.strokeStyle = 'rgba(120,100,60,0.45)'; ctx.lineWidth = 5;
        ctx.beginPath(); ctx.moveTo(x - 6, y); ctx.bezierCurveTo(x - 6, y + 8, x + 6, y + 8, x + 6, y + 16); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,255,250,0.55)'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(x + 6, y); ctx.bezierCurveTo(x + 6, y + 8, x - 6, y + 8, x - 6, y + 16); ctx.stroke();
      }
    }
  });

  // the jumper's front: a big diamond panel up the middle, cables either side
  painter('sp_tee_aran', function (ctx) {
    ctx.strokeStyle = 'rgba(120,100,60,0.55)'; ctx.lineWidth = 4;
    for (var y = -16; y < CELL; y += 32) {
      ctx.beginPath(); ctx.moveTo(64, y); ctx.lineTo(88, y + 16); ctx.lineTo(64, y + 32); ctx.lineTo(40, y + 16);
      ctx.closePath(); ctx.stroke();
    }
    ctx.fillStyle = 'rgba(120,100,60,0.35)';
    for (y = 0; y < CELL; y += 32) { ctx.beginPath(); ctx.arc(64, y + 16, 3, 0, Math.PI * 2); ctx.fill(); }
    [20, 108].forEach(function (x) {
      for (var yy = 0; yy < CELL; yy += 16) {
        ctx.strokeStyle = 'rgba(120,100,60,0.5)'; ctx.lineWidth = 5;
        ctx.beginPath(); ctx.moveTo(x - 6, yy); ctx.bezierCurveTo(x - 6, yy + 8, x + 6, yy + 8, x + 6, yy + 16); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,255,250,0.6)'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(x + 6, yy); ctx.bezierCurveTo(x + 6, yy + 8, x - 6, yy + 8, x - 6, yy + 16); ctx.stroke();
      }
    });
  });

  // corduroy: soft ridges running down the leg
  painter('sp_corduroy', function (ctx) {
    for (var x = 0; x < CELL; x += 6) {
      ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.fillRect(x, 0, 3, CELL);
      ctx.fillStyle = 'rgba(0,0,0,0.16)'; ctx.fillRect(x + 4, 0, 1, CELL);
    }
  });

  // the crios: zigzags of red, green, blue and cream woven tight
  painter('sp_crios', function (ctx) {
    var bands = ['#c43a2a', '#2f8a3a', '#2a4ab0', '#ece4cc', '#e8b23a'];
    for (var row = 0; row < 8; row++) {
      ctx.fillStyle = bands[row % bands.length];
      ctx.beginPath();
      for (var x = 0; x <= CELL; x += 16) {
        ctx.lineTo(x, row * 16 + (x / 16 % 2 ? 0 : 10));
      }
      for (x = CELL; x >= 0; x -= 16) ctx.lineTo(x, row * 16 + 16 + (x / 16 % 2 ? 0 : 10));
      ctx.closePath(); ctx.fill();
    }
  });

  // an accordion's end: a grille of fretwork over the reeds
  painter('sp_accordion', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(16, 16, 96, 96);
    ctx.strokeStyle = '#e8b23a'; ctx.lineWidth = 3; ctx.strokeRect(16, 16, 96, 96);
    ctx.strokeStyle = 'rgba(232,178,58,0.8)'; ctx.lineWidth = 2;
    triskele(ctx, 64, 64, 34, 3);
  });

  painter('stencil_sp25', stencil({ top: 'EMERALD', bottom: 'JAMBOREE 2025', icon: 'fiddle',
                                    ink: 'rgba(154,255,106,0.95)', glow: '#4fc46e',
                                    font: 'Georgia, serif', frame: 'box', size: 17, size2: 14 }));

  // -- 2026, the Leprechaun's Last Laugh: a joke shop's jack-in-the-boxes

  // motley: gold diamonds over the part's own green, with a dark green
  // diamond between each and a thin gold seam
  painter('sp26_motley', function (ctx) {
    var n = 4, w = CELL / n, h = CELL / n;
    for (var r = -1; r <= n; r++) {
      for (var c = -1; c <= n; c++) {
        var x = c * w + (r % 2 ? w / 2 : 0), y = r * h / 1;
        ctx.fillStyle = (r + c) % 2 ? 'rgba(232,192,64,0.95)' : 'rgba(10,40,20,0.32)';
        ctx.beginPath();
        ctx.moveTo(x + w / 2, y); ctx.lineTo(x + w, y + h / 2);
        ctx.lineTo(x + w / 2, y + h); ctx.lineTo(x, y + h / 2); ctx.closePath();
        ctx.fill();
        ctx.strokeStyle = 'rgba(255,226,120,0.55)'; ctx.lineWidth = 1.5; ctx.stroke();
      }
    }
  });

  // a jack-in-the-box's side panel: a gold frame, a cream field, a shamrock
  // and "HA!" in red
  painter('sp26_jackside', function (ctx) {
    ctx.fillStyle = '#e8c040'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#f6efd8'; ctx.fillRect(10, 10, 108, 108);
    ctx.strokeStyle = '#b8901c'; ctx.lineWidth = 3; ctx.strokeRect(16, 16, 96, 96);
    spShamrock(ctx, 64, 54, 26, '#2a9a48', 0.15);
    ctx.fillStyle = '#e0342a'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 26px Georgia, serif'; ctx.fillText('HA!', 64, 96);
  });

  // the crate's front: Lep's portrait, winking, in an oval frame, over a
  // banner that says what to do
  painter('sp26_jackfront', function (ctx) {
    ctx.fillStyle = '#15602c'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#e8c040';
    ctx.beginPath(); ctx.ellipse(64, 54, 44, 48, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#fff3d6';
    ctx.beginPath(); ctx.ellipse(64, 54, 38, 42, 0, 0, Math.PI * 2); ctx.fill();
    // beard and face
    ctx.fillStyle = '#e06a24';
    ctx.beginPath(); ctx.ellipse(64, 70, 26, 22, 0, 0, Math.PI); ctx.fill();
    ctx.fillStyle = '#f4c49c';
    ctx.beginPath(); ctx.ellipse(64, 60, 20, 17, 0, 0, Math.PI * 2); ctx.fill();
    // hat
    ctx.fillStyle = '#1f7a3a'; ctx.fillRect(44, 22, 40, 24); ctx.fillRect(36, 42, 56, 6);
    ctx.fillStyle = '#16171b'; ctx.fillRect(44, 38, 40, 5);
    ctx.fillStyle = '#e8c040'; ctx.fillRect(60, 37, 8, 7);
    // the wink, the grin
    ctx.strokeStyle = '#16171b'; ctx.lineWidth = 3; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(51, 57); ctx.lineTo(59, 57); ctx.stroke();
    ctx.fillStyle = '#16171b'; ctx.beginPath(); ctx.arc(71, 56, 3.5, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(64, 64, 9, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke();
    ctx.fillStyle = '#ffd34a'; ctx.fillRect(66, 66, 4, 4);
    // the banner
    ctx.fillStyle = '#e0342a'; ctx.fillRect(10, 100, 108, 22);
    ctx.fillStyle = '#ffffff'; ctx.font = 'bold 14px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('TURN ME!', 64, 112);
  });

  // the lid: a gold rosette that says, as clearly as it can, DO NOT OPEN
  painter('sp26_lidtop', function (ctx) {
    ctx.fillStyle = '#15602c'; ctx.fillRect(0, 0, CELL, CELL);
    for (var k = 0; k < 16; k++) {
      ctx.fillStyle = k % 2 ? '#e8c040' : '#2a9a48';
      ctx.beginPath(); ctx.moveTo(64, 64);
      ctx.arc(64, 64, 60, k / 16 * Math.PI * 2, (k + 1) / 16 * Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = '#f6efd8'; ctx.beginPath(); ctx.arc(64, 64, 34, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#e0342a'; ctx.lineWidth = 4; ctx.stroke();
    ctx.fillStyle = '#e0342a'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 15px Verdana, sans-serif';
    ctx.fillText('DO NOT', 64, 56); ctx.fillText('OPEN', 64, 74);
  });

  painter('stencil_sp26', stencil({ top: 'LAST', bottom: 'LAUGH 2026', icon: 'jackbox',
                                    ink: 'rgba(58,216,106,0.95)', glow: '#e8c040',
                                    font: 'Georgia, serif', frame: 'round', size: 18, size2: 14 }));

  // a custard pie's top: custard yellow with swirls of cream and a crust lip
  painter('sp26_custard', function (ctx) {
    ctx.fillStyle = '#f4de7a'; ctx.fillRect(0, 0, CELL, CELL);
    var rnd = scatter(2026);
    for (var k = 0; k < 14; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 6 + rnd() * 10;
      ctx.fillStyle = 'rgba(255,252,236,0.9)';
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(230,200,120,0.8)'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(x, y, r * 0.55, 0.3, 4.6); ctx.stroke();
    }
    ctx.fillStyle = 'rgba(200,140,60,0.55)'; ctx.fillRect(0, 118, CELL, 10);
  });

  // the boxing glove on the spring: laces, a seam, and POW
  painter('sp26_glove', function (ctx) {
    ctx.clearRect(0, 0, CELL, CELL);
    ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(64, 64, 48, 0.7 * Math.PI, 2.3 * Math.PI); ctx.stroke();
    ctx.fillStyle = '#ffd34a'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 30px Impact, Verdana, sans-serif';
    ctx.strokeStyle = '#16171b'; ctx.lineWidth = 5;
    ctx.strokeText('POW!', 64, 66); ctx.fillText('POW!', 64, 66);
  });

  // the whirligig beanie's gores: four colours round the crown
  painter('sp26_gores', function (ctx) {
    var cols = ['#e0342a', '#2a9a48', '#e8c040', '#f6efd8'];
    for (var k = 0; k < 8; k++) {
      ctx.fillStyle = cols[k % 4];
      ctx.fillRect(k * 16, 0, 16, CELL);
    }
    ctx.fillStyle = 'rgba(0,0,0,0.12)';
    for (k = 0; k < 8; k++) ctx.fillRect(k * 16 + 14, 0, 2, CELL);
  });

  // a can of Mixed Nuts (it is not nuts)
  painter('sp26_nutcan', function (ctx) {
    ctx.fillStyle = '#d4d9e0'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#c0281e'; ctx.fillRect(0, 22, CELL, 84);
    ctx.fillStyle = '#e8c040'; ctx.fillRect(0, 26, CELL, 4); ctx.fillRect(0, 98, CELL, 4);
    ctx.fillStyle = '#ffe9a8'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 18px Georgia, serif'; ctx.fillText('MIXED', 64, 46);
    ctx.fillText('NUTS', 64, 66);
    ctx.font = 'bold 10px Verdana, sans-serif'; ctx.fillText('DELUXE ★ FRESH', 64, 86);
    ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.fillRect(8, 0, 6, CELL);
  });

  // a fool's bob, quartered green and gold, with strands
  painter('sp26_quarters', function (ctx) {
    // quartered round the head, so every side of it shows both colours
    for (var q = 0; q < 4; q++) {
      ctx.fillStyle = q % 2 ? '#e8c040' : '#2a9a48';
      ctx.fillRect(q * CELL / 4, 0, CELL / 4, CELL);
    }
    var rnd = scatter(26);
    for (var k = 0; k < 40; k++) {
      var x = rnd() * CELL;
      ctx.strokeStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.16)' : 'rgba(255,255,255,0.14)';
      ctx.lineWidth = 1 + rnd() * 1.5;
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + (rnd() - 0.5) * 6, CELL); ctx.stroke();
    }
  });

  // the cloth on a spring snake: green with yellow zigzags
  painter('sp26_snakeskin', function (ctx) {
    ctx.fillStyle = '#2f9a3e'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#ffd84a'; ctx.lineWidth = 6; ctx.lineJoin = 'round';
    for (var y = 12; y < CELL + 16; y += 32) {
      ctx.beginPath();
      for (var x = -16; x <= CELL + 16; x += 16) ctx.lineTo(x, y + ((x / 16) % 2 ? 10 : -10));
      ctx.stroke();
    }
    ctx.fillStyle = 'rgba(255,255,255,0.18)';
    for (y = 0; y < CELL; y += 32) ctx.fillRect(0, y + 22, CELL, 3);
  });

  // the loud jacket's front: lapels, a white shirt, a red bow tie, the
  // squirting shamrock in the buttonhole and the joy buzzer in the pocket
  painter('sp26_tee_jacket', function (ctx) {
    ctx.clearRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#f6f4ee';
    ctx.beginPath(); ctx.moveTo(48, 0); ctx.lineTo(80, 0); ctx.lineTo(64, 70); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#15602c';
    ctx.beginPath(); ctx.moveTo(30, 0); ctx.lineTo(48, 0); ctx.lineTo(64, 72); ctx.lineTo(44, 40);
    ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(98, 0); ctx.lineTo(80, 0); ctx.lineTo(64, 72); ctx.lineTo(84, 40);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#e0342a';
    ctx.beginPath(); ctx.moveTo(52, 8); ctx.lineTo(64, 14); ctx.lineTo(76, 8); ctx.lineTo(76, 22);
    ctx.lineTo(64, 16); ctx.lineTo(52, 22); ctx.closePath(); ctx.fill();
    spShamrock(ctx, 36, 30, 10, '#9aff6a', -0.3);
    ctx.fillStyle = '#e8c040';
    [86, 96, 106].forEach(function (y) { ctx.beginPath(); ctx.arc(64, y, 3.5, 0, Math.PI * 2); ctx.fill(); });
    ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(84, 34, 22, 3);
    ctx.fillStyle = '#c9d2dc'; ctx.beginPath(); ctx.arc(95, 31, 5, 0, Math.PI * 2); ctx.fill();
  });

  // the belt: HA HA HA, stamped round it
  painter('sp26_haha', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0)'; ctx.clearRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#e8c040'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 30px Georgia, serif';
    ctx.fillText('HA', 32, 64); ctx.fillText('HA', 96, 64);
    ctx.fillStyle = 'rgba(232,192,64,0.6)'; ctx.fillRect(0, 26, CELL, 3); ctx.fillRect(0, 99, CELL, 3);
  });

  // a check you can hear across the room
  painter('sp26_loudcheck', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0)'; ctx.clearRect(0, 0, CELL, CELL);
    for (var k = 0; k < 4; k++) {
      ctx.fillStyle = 'rgba(232,192,64,0.55)';
      ctx.fillRect(k * 32 + 4, 0, 12, CELL); ctx.fillRect(0, k * 32 + 4, CELL, 12);
      ctx.fillStyle = 'rgba(224,52,42,0.7)';
      ctx.fillRect(k * 32 + 22, 0, 3, CELL); ctx.fillRect(0, k * 32 + 22, CELL, 3);
    }
    ctx.fillStyle = 'rgba(255,240,160,0.75)';
    for (var a = 0; a < 4; a++) for (var b = 0; b < 4; b++) ctx.fillRect(a * 32 + 4, b * 32 + 4, 12, 12);
  });

  // the sign the KICK ME slapstick leaves behind
  painter('sp26_kickme', function (ctx) {
    ctx.fillStyle = '#fbf7ea'; ctx.fillRect(6, 14, 116, 100);
    ctx.fillStyle = 'rgba(220,210,170,0.8)';
    ctx.fillRect(2, 8, 26, 12); ctx.fillRect(100, 8, 26, 12);
    ctx.fillStyle = '#16171b'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 34px Impact, Verdana, sans-serif';
    ctx.fillText('KICK', 64, 50); ctx.fillText('ME', 64, 86);
    spShamrock(ctx, 104, 100, 7, '#2a9a48', 0.2);
  });

  // @@ sp26 painters go above this line @@

  // @@ stpatricks painters go above this line @@

  /* ----------------------------------------------------------- Easter
     The decals of the Easter crates, 2022 to 2026. */
  // -- 2022, the Eggstravaganza: pastel paint, straw, knitting and wicker

  // a painted egg's spots: a scatter of pastel dots, each with a highlight,
  // on transparency so the egg keeps its own colour underneath
  painter('ea_eggdots', function (ctx) {
    var rnd = scatter(2022);
    var cols = ['#ffffff', '#ff9cc9', '#ffe58a', '#8fe3c0', '#9fd4ff'];
    for (var k = 0; k < 26; k++) {
      var x = rnd() * CELL, y = 6 + rnd() * (CELL - 12), r = 3 + rnd() * 4;
      var c = cols[k % cols.length];
      around(ctx, x, y, function (g) {
        g.fillStyle = 'rgba(60,30,80,0.18)';
        g.beginPath(); g.arc(0.8, 1.2, r, 0, Math.PI * 2); g.fill();
        g.fillStyle = c;
        g.beginPath(); g.arc(0, 0, r, 0, Math.PI * 2); g.fill();
        g.fillStyle = 'rgba(255,255,255,0.6)';
        g.beginPath(); g.arc(-r * 0.35, -r * 0.35, r * 0.3, 0, Math.PI * 2); g.fill();
      });
    }
  });

  // plaited straw: rows of short diagonal strands, light and dark, for a
  // bonnet, a sun hat or a nest
  painter('ea_straw', function (ctx) {
    ctx.lineCap = 'round';
    for (var row = 0; row < 16; row++) {
      var y = row * 8 + 4, lean = row % 2 ? 1 : -1;
      for (var x = -8; x < CELL + 8; x += 8) {
        ctx.strokeStyle = 'rgba(120,80,20,0.35)'; ctx.lineWidth = 3;
        ctx.beginPath(); ctx.moveTo(x - 3 * lean, y - 3); ctx.lineTo(x + 3 * lean, y + 3); ctx.stroke();
        ctx.strokeStyle = 'rgba(255,248,220,0.45)'; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(x - 3 * lean, y - 3.6); ctx.lineTo(x + 3 * lean, y + 2.4); ctx.stroke();
      }
    }
  });

  // an egg cosy's knitting: pastel stripes, every row of it stitched in Vs
  painter('ea_cosy', function (ctx) {
    var cols = ['#ff9cc9', '#fff6e0', '#8fe3c0', '#fff6e0', '#ffe58a', '#fff6e0', '#9fd4ff', '#fff6e0'];
    for (var b = 0; b < 8; b++) {
      ctx.fillStyle = cols[b]; ctx.fillRect(0, b * 16, CELL, 16);
    }
    ctx.strokeStyle = 'rgba(0,0,0,0.13)'; ctx.lineWidth = 2;
    for (var y = 0; y < CELL; y += 8) {
      for (var x = 0; x < CELL; x += 8) {
        ctx.beginPath(); ctx.moveTo(x, y + 1); ctx.lineTo(x + 4, y + 7); ctx.lineTo(x + 8, y + 1); ctx.stroke();
      }
    }
  });

  // wicker: an over-and-under weave of cane round upright stakes
  painter('ea_wicker', function (ctx) {
    for (var row = 0; row < 8; row++) {
      for (var col = 0; col < 8; col++) {
        var x = col * 16, y = row * 16, over = (row + col) % 2;
        ctx.fillStyle = over ? 'rgba(255,240,200,0.30)' : 'rgba(90,50,10,0.28)';
        ctx.fillRect(x, y + 2, 16, 12);
        ctx.fillStyle = 'rgba(70,40,10,0.45)';
        ctx.fillRect(x + (over ? 14 : 0), y, 2, 16);
        ctx.fillStyle = 'rgba(255,250,230,0.35)';
        ctx.fillRect(x + 2, y + 3, 11, 2);
      }
    }
  });

  // dungarees in zig-zag stripes, the crack in an egg over and over
  painter('ea_zigzag', function (ctx) {
    ctx.fillStyle = '#c7a8f0'; ctx.fillRect(0, 0, CELL, CELL);
    var cols = ['#ff9cc9', '#fff6e0', '#8fe3c0', '#ffe58a'];
    ctx.lineWidth = 6; ctx.lineJoin = 'round';
    for (var row = 0; row < 8; row++) {
      ctx.strokeStyle = cols[row % cols.length];
      var y = row * 16 + 8;
      ctx.beginPath();
      for (var x = -8; x <= CELL + 8; x += 16) {
        ctx[x === -8 ? 'moveTo' : 'lineTo'](x, y - 4);
        ctx.lineTo(x + 8, y + 4);
      }
      ctx.stroke();
    }
  });

  // the hunt marshal's badge: a painted egg under a magnifying glass
  painter('ea_tee_marshal', function (ctx) {
    ctx.fillStyle = '#fff6e0';
    ctx.beginPath(); ctx.arc(64, 54, 38, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#ff6fae'; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.arc(64, 54, 38, 0, Math.PI * 2); ctx.stroke();
    drawIcon(ctx, 'egg', 38, 26, 52, false);
    ctx.strokeStyle = '#4a3a5a'; ctx.lineWidth = 5;
    ctx.beginPath(); ctx.arc(74, 46, 13, 0, Math.PI * 2); ctx.stroke();
    ctx.lineWidth = 7; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(84, 56); ctx.lineTo(96, 70); ctx.stroke();
    ctx.fillStyle = '#4a3a5a'; ctx.font = 'bold 15px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('HUNT', 64, 104);
    ctx.font = 'bold 11px Verdana, sans-serif';
    ctx.fillText('MARSHAL', 64, 119);
  });

  // pastel gingham, for a ribbon or a picnic
  painter('ea_gingham', function (ctx) {
    for (var k = 0; k < 8; k++) {
      ctx.fillStyle = 'rgba(255,255,255,0.35)';
      ctx.fillRect(k * 16, 0, 8, CELL);
      ctx.fillRect(0, k * 16, CELL, 8);
    }
  });

  painter('stencil_ea22', stencil({ top: 'EGGSTRAVAGANZA', bottom: 'SPRING  2022', icon: 'egg',
                                    size: 11, ink: 'rgba(122,72,160,0.88)', frame: 'round' }));

  // -- 2023, Bunny Burrow: turf, earth, corduroy and garden twine

  // turf: blades of grass in three greens and a clover or two, on
  // transparency over whatever green the hill is
  painter('ea_turf', function (ctx) {
    var rnd = scatter(2023);
    ctx.lineCap = 'round';
    for (var k = 0; k < 220; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, h = 5 + rnd() * 8, lean = (rnd() - 0.5) * 5;
      var shade = rnd();
      ctx.strokeStyle = shade > 0.66 ? 'rgba(230,255,190,0.55)' : (shade > 0.33 ? 'rgba(40,90,20,0.45)'
                                                                              : 'rgba(120,190,70,0.5)');
      ctx.lineWidth = 1.6;
      around(ctx, x, y, function (g) {
        g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(lean * 0.3, -h * 0.6, lean, -h); g.stroke();
      });
    }
    for (k = 0; k < 7; k++) {
      var cx = rnd() * CELL, cy = rnd() * CELL;
      around(ctx, cx, cy, function (g) {
        g.fillStyle = 'rgba(255,255,255,0.85)';
        for (var p = 0; p < 5; p++) {
          var a = p * Math.PI * 2 / 5;
          g.beginPath(); g.arc(Math.cos(a) * 2.2, Math.sin(a) * 2.2, 1.6, 0, Math.PI * 2); g.fill();
        }
        g.fillStyle = '#ffd84a'; g.beginPath(); g.arc(0, 0, 1.3, 0, Math.PI * 2); g.fill();
      });
    }
  });

  // dug earth: dark loam, pebbles, and roots wandering through it
  painter('ea_earth', function (ctx) {
    var rnd = scatter(523);
    ctx.fillStyle = '#6a4428'; ctx.fillRect(0, 0, CELL, CELL);
    for (var k = 0; k < 160; k++) {
      ctx.fillStyle = 'rgba(' + (rnd() > 0.5 ? '40,22,10' : '150,110,70') + ',' + (0.15 + rnd() * 0.25) + ')';
      ctx.beginPath(); ctx.arc(rnd() * CELL, rnd() * CELL, 1 + rnd() * 3, 0, Math.PI * 2); ctx.fill();
    }
    ctx.strokeStyle = 'rgba(210,170,120,0.55)'; ctx.lineWidth = 2; ctx.lineCap = 'round';
    for (k = 0; k < 6; k++) {
      var x = rnd() * CELL, y = rnd() * 40;
      ctx.beginPath(); ctx.moveTo(x, y);
      for (var s = 0; s < 4; s++) { x += (rnd() - 0.5) * 24; y += 14 + rnd() * 10; ctx.lineTo(x, y); }
      ctx.stroke();
    }
    for (k = 0; k < 12; k++) {
      ctx.fillStyle = 'rgba(190,180,170,0.8)';
      ctx.beginPath(); ctx.ellipse(rnd() * CELL, rnd() * CELL, 3 + rnd() * 3, 2 + rnd() * 2, rnd() * 3, 0, Math.PI * 2);
      ctx.fill();
    }
    // a band of turf along the top edge, where the grass meets the soil
    ctx.fillStyle = '#5aa83a'; ctx.fillRect(0, 0, CELL, 10);
    for (var x2 = 0; x2 < CELL; x2 += 4) {
      ctx.beginPath(); ctx.moveTo(x2, 10); ctx.lineTo(x2 + 2, 16 + (x2 % 12) / 2); ctx.lineTo(x2 + 4, 10); ctx.fill();
    }
  });

  // a jumper with a carrot knitted into the front
  painter('ea_tee_carrot', function (ctx) {
    ctx.save();
    ctx.translate(64, 64); ctx.rotate(-0.5);
    ctx.fillStyle = '#ff8c2a';
    ctx.beginPath(); ctx.moveTo(-14, -30); ctx.quadraticCurveTo(0, -40, 14, -30);
    ctx.lineTo(2, 44); ctx.lineTo(-2, 44); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = 'rgba(150,60,10,0.6)'; ctx.lineWidth = 2.5;
    [-14, 0, 14, 28].forEach(function (y) {
      ctx.beginPath(); ctx.moveTo(-8 + (y + 30) / 10, y); ctx.lineTo(2, y + 3); ctx.stroke();
    });
    ctx.fillStyle = '#4caf3a';
    [[-10, -0.5], [0, 0], [10, 0.5]].forEach(function (l) {
      ctx.save(); ctx.translate(l[0] * 0.6, -36); ctx.rotate(l[1]);
      ctx.beginPath(); ctx.ellipse(0, -14, 5, 15, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore();
    });
    ctx.restore();
    ctx.strokeStyle = 'rgba(0,0,0,0.12)'; ctx.lineWidth = 2;
    for (var y = 0; y < CELL; y += 8) {
      for (var x = 0; x < CELL; x += 8) {
        ctx.beginPath(); ctx.moveTo(x, y + 1); ctx.lineTo(x + 4, y + 7); ctx.lineTo(x + 8, y + 1); ctx.stroke();
      }
    }
  });

  // corduroy: soft raised ribs running down the leg
  painter('ea_cord', function (ctx) {
    for (var x = 0; x < CELL; x += 6) {
      ctx.fillStyle = 'rgba(255,255,255,0.13)'; ctx.fillRect(x, 0, 3, CELL);
      ctx.fillStyle = 'rgba(0,0,0,0.16)'; ctx.fillRect(x + 4, 0, 1.5, CELL);
    }
  });

  // garden twine: a twisted cord, wound round and round
  painter('ea_twine', function (ctx) {
    ctx.fillStyle = '#c9a46a'; ctx.fillRect(0, 0, CELL, CELL);
    for (var x = -CELL; x < CELL * 2; x += 10) {
      ctx.strokeStyle = 'rgba(110,80,40,0.55)'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + CELL * 0.4, CELL); ctx.stroke();
      ctx.strokeStyle = 'rgba(255,240,200,0.35)'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(x + 4, 0); ctx.lineTo(x + 4 + CELL * 0.4, CELL); ctx.stroke();
    }
  });

  // a carrot-patch seed packet, for the quiver
  painter('ea_seeds', function (ctx) {
    ctx.fillStyle = '#fff3d8'; ctx.fillRect(14, 6, 100, 116);
    ctx.fillStyle = '#5aa83a'; ctx.fillRect(14, 6, 100, 24);
    ctx.fillStyle = '#fff3d8'; ctx.font = 'bold 15px Georgia, serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('CARROTS', 64, 19);
    drawIcon(ctx, 'bunny', 34, 34, 60, false);
    ctx.fillStyle = '#6a4428'; ctx.font = 'bold 11px Georgia, serif';
    ctx.fillText('BURROW HILL', 64, 108);
  });

  painter('stencil_ea23', stencil({ top: 'BUNNY BURROW', bottom: 'WIPE YOUR PAWS', icon: 'bunny',
                                    size: 14, size2: 11, ink: 'rgba(70,40,20,0.85)',
                                    font: 'Georgia, serif', frame: 'round' }));

  /* -- 2024 The Great Hatch: the barn, the incubator, straw and down */

  // fit a line of text across a long thin plate: squeezed to the width and
  // drawn tall, so it reads right once the plate stretches it back out
  function ea24Plate(ctx, text, stretch, colour) {
    ctx.save(); ctx.translate(64, 66);
    ctx.font = 'bold 60px Georgia, serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var w = ctx.measureText(text).width;
    ctx.scale(Math.min(stretch, 116 / w), 1);
    ctx.fillStyle = colour; ctx.fillText(text, 0, 0);
    ctx.restore();
  }

  // barn boards: red planks, their grain, the gaps and a nail at each end
  painter('ea24_barnboards', function (ctx) {
    var rnd = scatter(503);
    for (var x = 0; x < CELL; x += 16) {
      ctx.fillStyle = 'rgba(0,0,0,0.30)'; ctx.fillRect(x, 0, 2, CELL);
      ctx.fillStyle = 'rgba(255,255,255,0.06)'; ctx.fillRect(x + 2, 0, 3, CELL);
      for (var k = 0; k < 5; k++) {
        ctx.strokeStyle = 'rgba(60,10,6,' + (0.10 + rnd() * 0.12) + ')'; ctx.lineWidth = 1;
        var gx = x + 4 + rnd() * 9;
        ctx.beginPath(); ctx.moveTo(gx, 0); ctx.bezierCurveTo(gx + 3, 40, gx - 3, 90, gx + 1, CELL); ctx.stroke();
      }
      ctx.fillStyle = 'rgba(30,20,16,0.6)';
      ctx.beginPath(); ctx.arc(x + 8, 8, 1.6, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(x + 8, CELL - 8, 1.6, 0, Math.PI * 2); ctx.fill();
    }
    for (k = 0; k < 30; k++) {
      ctx.fillStyle = 'rgba(255,240,220,' + (0.04 + rnd() * 0.08) + ')';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 3 + rnd() * 8, 1 + rnd() * 2);
    }
  });

  // burlap: a coarse open weave
  painter('ea24_burlap', function (ctx) {
    for (var y = 0; y < CELL; y += 5) {
      ctx.fillStyle = 'rgba(80,50,20,0.22)'; ctx.fillRect(0, y, CELL, 2);
      ctx.fillStyle = 'rgba(255,240,200,0.10)'; ctx.fillRect(0, y + 2, CELL, 1);
    }
    for (var x = 0; x < CELL; x += 5) {
      ctx.fillStyle = 'rgba(80,50,20,0.18)'; ctx.fillRect(x, 0, 2, CELL);
    }
    var rnd = scatter(509);
    ctx.strokeStyle = 'rgba(80,50,20,0.25)'; ctx.lineWidth = 1;
    for (var k = 0; k < 20; k++) {
      var sx = rnd() * CELL, sy = rnd() * CELL;
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + rnd() * 10 - 5, sy + rnd() * 10 - 5); ctx.stroke();
    }
  });

  // the incubator's cabinet: varnished oak, a fielded panel on every face
  painter('ea24_cabinet', function (ctx) {
    var rnd = scatter(521);
    for (var y = 0; y < CELL; y += 3) {
      ctx.fillStyle = 'rgba(70,30,6,' + (0.04 + rnd() * 0.10) + ')';
      ctx.fillRect(0, y + Math.sin(y / 9) * 2, CELL, 1.5);
    }
    ctx.strokeStyle = 'rgba(50,20,4,0.55)'; ctx.lineWidth = 3; ctx.strokeRect(12, 14, 104, 100);
    ctx.strokeStyle = 'rgba(255,230,180,0.30)'; ctx.lineWidth = 1.5; ctx.strokeRect(16, 18, 96, 92);
    var g = ctx.createLinearGradient(0, 0, CELL, CELL);
    g.addColorStop(0, 'rgba(255,240,200,0.14)'); g.addColorStop(0.5, 'rgba(255,240,200,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
  });

  // a belt of little chicks, one behind the other, follow-my-leader
  painter('ea24_chickrow', function (ctx) {
    ctx.fillStyle = '#6a4a2a'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(0, 0, CELL, 10); ctx.fillRect(0, CELL - 10, CELL, 10);
    for (var x = 16; x < CELL; x += 32) {
      ctx.fillStyle = '#ffd93a';
      ctx.beginPath(); ctx.ellipse(x, 72, 12, 10, 0, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(x + 10, 58, 7, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#e8901a';
      ctx.beginPath(); ctx.moveTo(x + 16, 57); ctx.lineTo(x + 22, 59); ctx.lineTo(x + 16, 61); ctx.fill();
      ctx.fillRect(x - 4, 82, 2, 8); ctx.fillRect(x + 3, 82, 2, 8);
      ctx.fillStyle = '#16171b'; ctx.beginPath(); ctx.arc(x + 12, 56, 1.5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(200,150,20,0.6)';
      ctx.beginPath(); ctx.ellipse(x - 2, 70, 6, 4, -0.3, 0, Math.PI * 2); ctx.fill();
    }
  });

  // an egg coddler: white china painted with a band of blue forget-me-nots
  painter('ea24_coddler', function (ctx) {
    ctx.fillStyle = '#2a5ab0'; ctx.fillRect(0, 10, CELL, 4); ctx.fillRect(0, CELL - 14, CELL, 4);
    for (var x = 16; x < CELL; x += 32) {
      for (var p = 0; p < 5; p++) {
        var a = p * Math.PI * 2 / 5;
        ctx.fillStyle = '#5a8ae0';
        ctx.beginPath(); ctx.arc(x + Math.cos(a) * 7, 64 + Math.sin(a) * 7, 5, 0, Math.PI * 2); ctx.fill();
      }
      ctx.fillStyle = '#ffd93a'; ctx.beginPath(); ctx.arc(x, 64, 3, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#3a8a4a'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(x + 10, 70); ctx.quadraticCurveTo(x + 16, 84, x + 6, 92); ctx.stroke();
    }
  });

  // the incubator thermometer: a dial stuck at ninety-nine and a half
  painter('ea24_dial', function (ctx) {
    ctx.translate(64, 64);
    ctx.strokeStyle = '#2a2018'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(0, 0, 56, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = 'rgba(200,40,30,0.25)';
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, 50, -0.1 * Math.PI, 0.15 * Math.PI); ctx.closePath(); ctx.fill();
    for (var k = 0; k <= 22; k++) {
      var a = Math.PI * 0.75 + k * (Math.PI * 1.5 / 22), big = k % 2 === 0;
      ctx.lineWidth = big ? 2.5 : 1;
      ctx.beginPath(); ctx.moveTo(Math.cos(a) * (big ? 40 : 45), Math.sin(a) * (big ? 40 : 45));
      ctx.lineTo(Math.cos(a) * 50, Math.sin(a) * 50); ctx.stroke();
    }
    ctx.fillStyle = '#2a2018'; ctx.font = 'bold 12px Georgia, serif'; ctx.textAlign = 'center';
    ctx.fillText('°F', 0, 30);
    var na = Math.PI * 0.75 + (99.5 / 110) * Math.PI * 1.5;
    ctx.strokeStyle = '#c8281c'; ctx.lineWidth = 3; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.cos(na) * 42, Math.sin(na) * 42); ctx.stroke();
    ctx.fillStyle = '#2a2018'; ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI * 2); ctx.fill();
  });

  // down: soft fluff, wisps over wisps
  painter('ea24_down', function (ctx) {
    var rnd = scatter(523);
    ctx.lineCap = 'round';
    for (var i = 0; i < 220; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, a = rnd() * Math.PI * 2, l = 4 + rnd() * 7;
      ctx.strokeStyle = rnd() > 0.5 ? 'rgba(255,255,255,0.35)' : 'rgba(180,140,60,0.16)';
      ctx.lineWidth = 1 + rnd() * 1.5;
      around(ctx, x, y, function (g) {
        g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(Math.cos(a + 0.6) * l, Math.sin(a + 0.6) * l,
                                                          Math.cos(a) * l * 1.6, Math.sin(a) * l * 1.6);
        g.stroke();
      });
    }
  });

  // chicken legs: white feathers up top, then the yellow scaly shins
  painter('ea24_drumsticks', function (ctx) {
    for (var row = 0; row < 7; row++) {
      for (var x = -8; x < CELL; x += 16) {
        var y = row * 9 + 4;
        ctx.fillStyle = row % 2 ? 'rgba(220,210,190,0.55)' : 'rgba(255,255,255,0.6)';
        ctx.beginPath(); ctx.ellipse(x + (row % 2 ? 8 : 0), y, 9, 7, 0, 0, Math.PI); ctx.fill();
        ctx.strokeStyle = 'rgba(150,130,100,0.35)'; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.ellipse(x + (row % 2 ? 8 : 0), y, 9, 7, 0, 0, Math.PI); ctx.stroke();
      }
    }
    ctx.fillStyle = '#f2b23a'; ctx.fillRect(0, 66, CELL, 62);
    for (row = 0; row < 8; row++) {
      for (x = 0; x < CELL; x += 12) {
        ctx.strokeStyle = 'rgba(160,90,10,0.55)'; ctx.lineWidth = 1.5;
        ctx.beginPath(); ctx.arc(x + (row % 2 ? 6 : 0), 70 + row * 8, 6, 0, Math.PI); ctx.stroke();
      }
    }
  });

  // the feed sack's label: CHICK CRUMBS, a chick and the weight
  painter('ea24_feedlabel', function (ctx) {
    ctx.fillStyle = '#f6efd8'; ctx.fillRect(2, 22, 124, 84);
    ctx.strokeStyle = '#2f6a2a'; ctx.lineWidth = 4; ctx.strokeRect(6, 26, 116, 76);
    ctx.fillStyle = '#ffd93a'; ctx.beginPath(); ctx.ellipse(26, 66, 13, 11, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(36, 52, 8, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#e8901a'; ctx.beginPath(); ctx.moveTo(43, 51); ctx.lineTo(50, 53); ctx.lineTo(43, 55); ctx.fill();
    ctx.fillStyle = '#c8281c'; ctx.font = 'bold 15px Georgia, serif'; ctx.textAlign = 'left';
    ctx.fillText('CHICK', 54, 54); ctx.fillText('CRUMBS', 54, 72);
    ctx.fillStyle = '#2f6a2a'; ctx.font = 'bold 9px Verdana, sans-serif'; ctx.fillText('NET WT 25 LB', 54, 90);
  });

  // red flannel plaid
  painter('ea24_flannel', function (ctx) {
    ctx.fillStyle = 'rgba(30,10,10,0.35)';
    for (var k = 0; k < CELL; k += 32) { ctx.fillRect(k, 0, 12, CELL); ctx.fillRect(0, k, CELL, 12); }
    ctx.fillStyle = 'rgba(255,230,210,0.25)';
    for (k = 20; k < CELL; k += 32) { ctx.fillRect(k, 0, 2, CELL); ctx.fillRect(0, k, CELL, 2); }
    ctx.fillStyle = 'rgba(0,0,0,0.06)';
    for (k = 0; k < CELL; k += 2) ctx.fillRect(0, k, CELL, 1);
  });

  // hay: golden straw every which way, bound by two strings
  painter('ea24_hay', function (ctx) {
    var rnd = scatter(541);
    ctx.lineCap = 'round';
    for (var i = 0; i < 260; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, a = (rnd() - 0.5) * 0.9, l = 10 + rnd() * 18;
      ctx.strokeStyle = rnd() > 0.5 ? 'rgba(255,240,170,0.45)' : 'rgba(140,100,20,0.35)';
      ctx.lineWidth = 1 + rnd() * 1.5;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); ctx.stroke();
    }
    ctx.fillStyle = 'rgba(120,80,30,0.8)'; ctx.fillRect(30, 0, 4, CELL); ctx.fillRect(94, 0, 4, CELL);
  });

  // the maker's plate on the incubator: HATCHWELL & SONS
  painter('ea24_incplate', function (ctx) {
    ctx.fillStyle = '#c9a227'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(0, 0, CELL, 30);
    ea24Plate(ctx, 'HATCHWELL & SONS', 0.5, '#3a2a10');
  });

  // goose feathers: rows of scalloped plumes, grey-tipped
  painter('ea24_plumage', function (ctx) {
    for (var row = 0; row < 12; row++) {
      for (var x = -8; x < CELL + 8; x += 16) {
        var cx = x + (row % 2 ? 8 : 0), cy = row * 11 + 6;
        ctx.fillStyle = 'rgba(255,255,255,0.35)';
        ctx.beginPath(); ctx.ellipse(cx, cy, 8, 9, 0, 0, Math.PI); ctx.fill();
        ctx.strokeStyle = 'rgba(120,120,130,0.45)'; ctx.lineWidth = 1.5;
        ctx.beginPath(); ctx.ellipse(cx, cy, 8, 9, 0, 0, Math.PI); ctx.stroke();
        ctx.strokeStyle = 'rgba(120,120,130,0.25)'; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx, cy + 8); ctx.stroke();
      }
    }
  });

  // a brooder lamp's reflector: spun aluminium, rings and a row of vents
  painter('ea24_reflector', function (ctx) {
    for (var y = 0; y < CELL; y += 4) {
      ctx.fillStyle = (y / 4) % 2 ? 'rgba(255,255,255,0.14)' : 'rgba(0,0,0,0.08)';
      ctx.fillRect(0, y, CELL, 2);
    }
    ctx.fillStyle = 'rgba(30,30,30,0.6)';
    for (var x = 6; x < CELL; x += 16) ctx.fillRect(x, 24, 8, 4);
    ctx.fillStyle = 'rgba(255,220,150,0.25)'; ctx.fillRect(0, CELL - 18, CELL, 18);
  });

  // roof shingles, row on row, weathered
  painter('ea24_shingles', function (ctx) {
    var rnd = scatter(547);
    for (var row = 0; row < 8; row++) {
      var y = row * 16;
      ctx.fillStyle = 'rgba(0,0,0,0.30)'; ctx.fillRect(0, y + 14, CELL, 2);
      for (var x = (row % 2 ? -10 : 0); x < CELL; x += 20) {
        ctx.fillStyle = 'rgba(0,0,0,0.30)'; ctx.fillRect(x, y, 2, 14);
        ctx.fillStyle = 'rgba(255,255,255,' + (0.03 + rnd() * 0.08) + ')'; ctx.fillRect(x + 3, y + 2, 15, 10);
      }
    }
  });

  // a speckled egg: brown freckles, a few big, most small
  painter('ea24_speckle', function (ctx) {
    var rnd = scatter(557);
    for (var k = 0; k < 120; k++) {
      var r = rnd() > 0.9 ? 2.5 + rnd() * 2 : 0.7 + rnd() * 1.3;
      ctx.fillStyle = 'rgba(' + (110 + Math.floor(rnd() * 40)) + ',70,40,' + (0.45 + rnd() * 0.4) + ')';
      ctx.beginPath(); ctx.ellipse(rnd() * CELL, rnd() * CELL, r, r * (0.7 + rnd() * 0.4), rnd() * 3, 0, Math.PI * 2);
      ctx.fill();
    }
  });

  // a flannel shirt's front: the placket, two pocket flaps, a feather tucked in
  painter('ea24_tee_pocket', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.20)'; ctx.fillRect(60, 0, 8, CELL);
    ctx.fillStyle = '#f2e8d4';
    for (var y = 14; y < CELL; y += 22) { ctx.beginPath(); ctx.arc(64, y, 3, 0, Math.PI * 2); ctx.fill(); }
    [26, 102].forEach(function (x) {
      ctx.strokeStyle = 'rgba(0,0,0,0.40)'; ctx.lineWidth = 2; ctx.strokeRect(x - 18, 34, 36, 34);
      ctx.fillStyle = 'rgba(0,0,0,0.18)';
      ctx.beginPath(); ctx.moveTo(x - 19, 32); ctx.lineTo(x + 19, 32); ctx.lineTo(x + 19, 42); ctx.lineTo(x, 48);
      ctx.lineTo(x - 19, 42); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#f2e8d4'; ctx.beginPath(); ctx.arc(x, 44, 2.5, 0, Math.PI * 2); ctx.fill();
    });
    ctx.fillStyle = '#f4efe4';
    ctx.beginPath(); ctx.ellipse(96, 22, 4, 14, 0.3, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(150,130,100,0.6)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(100, 36); ctx.lineTo(92, 8); ctx.stroke();
  });

  painter('stencil_ea24', stencil({ top: 'THE GREAT', bottom: 'HATCH  2024', icon: 'chick',
                                    ink: 'rgba(58,36,18,0.85)', font: 'Georgia, serif',
                                    frame: 'box' }));

  // @@ ea24 painters go above this line @@

  // -- 2025, the Choc-o-Lock: foil, cocoa, the vault and the kitchen

  // a little embossed plate's lettering, squeezed to fit
  function ea25Words(ctx, text, y, px, colour, font) {
    ctx.save(); ctx.translate(64, y);
    ctx.font = 'bold ' + px + 'px ' + (font || 'Georgia, serif');
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var w = ctx.measureText(text).width;
    ctx.scale(Math.min(1, 118 / w), 1);
    ctx.fillStyle = colour; ctx.fillText(text, 0, 0);
    ctx.restore();
  }

  // crinkled foil: facets catching the light and creases between them, on
  // transparency so the foil keeps its own colour
  painter('ea25_foil', function (ctx) {
    var rnd = scatter(601);
    for (var i = 0; i < 46; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 8 + rnd() * 14, a = rnd() * Math.PI * 2;
      var light = rnd() > 0.5;
      ctx.fillStyle = light ? 'rgba(255,255,255,' + (0.10 + rnd() * 0.22) + ')'
                            : 'rgba(60,30,0,' + (0.06 + rnd() * 0.16) + ')';
      around(ctx, x, y, function (g) {
        g.beginPath();
        for (var k = 0; k < 5; k++) {
          var t = a + k * 1.26 + (k % 2) * 0.3;
          g[k ? 'lineTo' : 'moveTo'](Math.cos(t) * r, Math.sin(t) * r * 0.8);
        }
        g.closePath(); g.fill();
      });
    }
    ctx.lineWidth = 1;
    for (i = 0; i < 40; i++) {
      var sx = rnd() * CELL, sy = rnd() * CELL, l = 6 + rnd() * 18, b = rnd() * Math.PI;
      ctx.strokeStyle = rnd() > 0.4 ? 'rgba(255,255,240,0.45)' : 'rgba(50,25,0,0.30)';
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx + Math.cos(b) * l, sy + Math.sin(b) * l); ctx.stroke();
    }
  });

  // cocoa dust: a soft bloom of powder over the chocolate
  painter('ea25_cocoa', function (ctx) {
    var rnd = scatter(607);
    ctx.fillStyle = 'rgba(150,100,70,0.30)'; ctx.fillRect(0, 0, CELL, CELL);
    for (var i = 0; i < 420; i++) {
      var r = 0.6 + rnd() * 1.6;
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(170,120,85,' + (0.25 + rnd() * 0.4) + ')'
                                  : 'rgba(40,20,10,' + (0.15 + rnd() * 0.3) + ')';
      ctx.beginPath(); ctx.arc(rnd() * CELL, rnd() * CELL, r, 0, Math.PI * 2); ctx.fill();
    }
  });

  // a bar of chocolate moulded in squares, each bevelled where the light
  // catches it
  painter('ea25_chocbar', function (ctx) {
    var n = 4, s = CELL / n;
    for (var r = 0; r < n; r++) {
      for (var c = 0; c < n; c++) {
        var x = c * s, y = r * s;
        ctx.fillStyle = 'rgba(0,0,0,0.38)'; ctx.fillRect(x, y, s, s);
        ctx.fillStyle = 'rgba(255,220,180,0.20)';
        ctx.beginPath(); ctx.moveTo(x + 3, y + 3); ctx.lineTo(x + s - 3, y + 3); ctx.lineTo(x + s - 9, y + 9);
        ctx.lineTo(x + 9, y + 9); ctx.lineTo(x + 9, y + s - 9); ctx.lineTo(x + 3, y + s - 3); ctx.closePath(); ctx.fill();
        ctx.fillStyle = 'rgba(0,0,0,0.22)';
        ctx.beginPath(); ctx.moveTo(x + s - 3, y + 3); ctx.lineTo(x + s - 3, y + s - 3); ctx.lineTo(x + 3, y + s - 3);
        ctx.lineTo(x + 9, y + s - 9); ctx.lineTo(x + s - 9, y + s - 9); ctx.lineTo(x + s - 9, y + 9); ctx.closePath(); ctx.fill();
        ctx.clearRect(x + 9, y + 9, s - 18, s - 18);
        ctx.fillStyle = 'rgba(255,230,200,0.08)'; ctx.fillRect(x + 9, y + 9, s - 18, (s - 18) / 2);
      }
    }
  });

  // the vault door: engine-turned gold, rings within rings, CHOC-O-LOCK
  // round the rim and the maker's sunburst in the middle
  painter('ea25_vaultdoor', function (ctx) {
    ctx.translate(64, 64);
    for (var k = 0; k < 36; k++) {
      ctx.strokeStyle = k % 2 ? 'rgba(255,255,220,0.22)' : 'rgba(90,50,0,0.18)';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(Math.cos(k) * 3, Math.sin(k) * 3, 60 - k * 1.4, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(70,40,0,0.55)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(0, 0, 58, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, 0, 44, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = 'rgba(70,40,0,0.75)'; ctx.font = 'bold 10px Georgia, serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var text = 'CHOC-O-LOCK  •  VAULT No. 4  •  ';
    for (var i = 0; i < text.length; i++) {
      var a = -Math.PI / 2 + (i / text.length) * Math.PI * 2;
      ctx.save(); ctx.rotate(a + Math.PI / 2); ctx.fillText(text[i], 0, -51); ctx.restore();
    }
    for (k = 0; k < 24; k++) {
      ctx.fillStyle = k % 2 ? 'rgba(255,250,210,0.30)' : 'rgba(90,50,0,0.18)';
      ctx.beginPath(); ctx.moveTo(0, 0);
      ctx.arc(0, 0, 42, k * Math.PI / 12, (k + 1) * Math.PI / 12); ctx.closePath(); ctx.fill();
    }
  });

  // the combination dial: a hundred ticks, a number every ten, the
  // pointer notch at the top
  painter('ea25_dial', function (ctx) {
    ctx.fillStyle = '#f6efdc'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.translate(64, 64);
    ctx.strokeStyle = '#1e1410';
    for (var k = 0; k < 100; k++) {
      var a = -Math.PI / 2 + k * Math.PI * 2 / 100, big = k % 10 === 0, mid = k % 5 === 0;
      ctx.lineWidth = big ? 3 : 1.4;
      var r0 = big ? 44 : (mid ? 50 : 54);
      ctx.beginPath(); ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0);
      ctx.lineTo(Math.cos(a) * 60, Math.sin(a) * 60); ctx.stroke();
    }
    ctx.fillStyle = '#1e1410'; ctx.font = 'bold 12px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    for (k = 0; k < 10; k++) {
      var b = -Math.PI / 2 + k * Math.PI * 2 / 10;
      ctx.fillText(String(k * 10), Math.cos(b) * 34, Math.sin(b) * 34);
    }
    ctx.fillStyle = '#c8202e';
    ctx.beginPath(); ctx.moveTo(0, -63); ctx.lineTo(-5, -56); ctx.lineTo(5, -56); ctx.closePath(); ctx.fill();
  });

  // the maker's plate on the lid
  painter('ea25_plate', function (ctx) {
    ctx.fillStyle = '#d8a52a'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(255,255,230,0.30)'; ctx.fillRect(0, 0, CELL, 40);
    ctx.strokeStyle = 'rgba(70,40,0,0.7)'; ctx.lineWidth = 4; ctx.strokeRect(4, 4, 120, 120);
    ea25Words(ctx, 'COCOA & CO.', 52, 34, '#3a1e08');
    ea25Words(ctx, 'VAULTS  •  EST. 1925', 92, 22, '#3a1e08');
  });

  painter('stencil_ea25', stencil({ top: 'CHOC-O-LOCK', bottom: 'EASTER  2025', icon: 'chocolate',
                                    ink: 'rgba(60,32,16,0.88)', font: 'Georgia, serif',
                                    frame: 'round' }));

  // hammered copper: a field of round dents, each lit on one side
  painter('ea25_hammered', function (ctx) {
    var rnd = scatter(613);
    for (var i = 0; i < 70; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 5 + rnd() * 5;
      around(ctx, x, y, function (g) {
        var grad = g.createRadialGradient(-r * 0.35, -r * 0.35, 1, 0, 0, r);
        grad.addColorStop(0, 'rgba(255,240,215,0.45)'); grad.addColorStop(0.55, 'rgba(255,230,200,0)');
        grad.addColorStop(0.9, 'rgba(90,30,0,0.10)'); grad.addColorStop(1, 'rgba(90,30,0,0)');
        g.fillStyle = grad; g.beginPath(); g.arc(0, 0, r, 0, Math.PI * 2); g.fill();
      });
    }
  });

  // strawberry seeds: little gold pips in their dimples
  painter('ea25_seeds', function (ctx) {
    for (var row = 0; row < 9; row++) {
      for (var x = 0; x < CELL; x += 16) {
        var cx = x + (row % 2 ? 8 : 0), cy = row * 14 + 6;
        ctx.fillStyle = 'rgba(120,0,10,0.35)';
        ctx.beginPath(); ctx.ellipse(cx, cy, 3.5, 4.5, 0, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#f2d66a';
        ctx.beginPath(); ctx.ellipse(cx, cy - 0.5, 1.6, 2.6, 0, 0, Math.PI * 2); ctx.fill();
      }
    }
    ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.fillRect(0, 0, CELL, 30);
  });

  // satin ribbon: a sheen running along it, a fine weave across
  painter('ea25_satin', function (ctx) {
    var g = ctx.createLinearGradient(0, 0, 0, CELL);
    g.addColorStop(0, 'rgba(0,0,0,0.18)'); g.addColorStop(0.35, 'rgba(255,255,255,0.30)');
    g.addColorStop(0.5, 'rgba(255,255,255,0.05)'); g.addColorStop(0.8, 'rgba(255,255,255,0.18)');
    g.addColorStop(1, 'rgba(0,0,0,0.20)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    for (var x = 0; x < CELL; x += 3) {
      ctx.fillStyle = 'rgba(255,255,255,0.05)'; ctx.fillRect(x, 0, 1, CELL);
    }
  });

  // the guide inside the lid: which truffle is which, drawn and named, and
  // one of them circled in pencil
  painter('ea25_menu', function (ctx) {
    ctx.fillStyle = '#f6ecd6'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#b8862a'; ctx.lineWidth = 3; ctx.strokeRect(4, 4, 120, 120);
    ctx.lineWidth = 1; ctx.strokeRect(8, 8, 112, 112);
    ea25Words(ctx, 'THE SELECTION', 17, 11, '#5a3018');
    var names = ['DARK', 'PRALINE', 'GOLD', 'HAZEL', 'ROSE', 'GANACHE', 'WHITE', 'COFFEE', 'MILK'];
    var fills = ['#3c2014', '#7a4626', '#f0be2c', '#7a4626', '#c8202e', '#3c2014', '#f4e6c6',
                 '#5a3420', '#7a4626'];
    for (var i = 0; i < 9; i++) {
      var cx = 28 + (i % 3) * 36, cy = 42 + Math.floor(i / 3) * 32;
      ctx.fillStyle = fills[i];
      ctx.beginPath(); ctx.arc(cx, cy, 9, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(60,30,10,0.6)'; ctx.stroke();
      ctx.fillStyle = '#5a3018'; ctx.font = 'bold 7px Verdana, sans-serif'; ctx.textAlign = 'center';
      ctx.fillText(names[i], cx, cy + 17);
    }
    // somebody's pencil ring round the coffee cream, and a sad face
    ctx.strokeStyle = 'rgba(60,60,70,0.85)'; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.ellipse(64, 107, 20, 16, 0.1, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(94, 96, 6, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(94, 101, 3, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke();
  });

  // a brown glassine sweet case: pleats round it, darker in the folds
  painter('ea25_case', function (ctx) {
    for (var x = 0; x < CELL; x += 8) {
      ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(x, 0, 3, CELL);
      ctx.fillStyle = 'rgba(255,230,200,0.18)'; ctx.fillRect(x + 4, 0, 2, CELL);
    }
    ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.fillRect(0, 0, CELL, 18);
  });

  // the combination, scrawled on a slip of paper
  painter('ea25_combo', function (ctx) {
    ctx.fillStyle = '#f6efdc'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = 'rgba(120,150,200,0.5)'; ctx.lineWidth = 1;
    for (var y = 22; y < CELL; y += 18) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(CELL, y); ctx.stroke(); }
    ctx.fillStyle = '#2a2a3a'; ctx.font = 'italic bold 20px Georgia, serif'; ctx.textAlign = 'center';
    ctx.fillText('L 40', 64, 36); ctx.fillText('R 25', 64, 72); ctx.fillText('L 0', 64, 108);
    ctx.fillStyle = 'rgba(90,48,24,0.55)';
    ctx.beginPath(); ctx.ellipse(104, 112, 12, 9, 0.5, 0, Math.PI * 2); ctx.fill();
  });

  // tempered chocolate's gloss: long soft highlights, a little bloom
  painter('ea25_gloss', function (ctx) {
    var g = ctx.createLinearGradient(0, 0, CELL, CELL);
    g.addColorStop(0, 'rgba(255,230,200,0.0)'); g.addColorStop(0.45, 'rgba(255,230,200,0.22)');
    g.addColorStop(0.55, 'rgba(255,230,200,0.0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    var rnd = scatter(617);
    for (var i = 0; i < 14; i++) {
      ctx.fillStyle = 'rgba(240,190,44,0.75)';
      var x = rnd() * CELL, y = rnd() * CELL;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 6, y + 1); ctx.lineTo(x + 4, y + 6); ctx.lineTo(x - 1, y + 4);
      ctx.closePath(); ctx.fill();
    }
  });

  // a cacao pod: deep ridges from end to end, ripening from yellow through
  // orange, a few brown blemishes
  painter('ea25_pod', function (ctx) {
    var g = ctx.createLinearGradient(0, 0, 0, CELL);
    g.addColorStop(0, 'rgba(255,220,80,0.30)'); g.addColorStop(0.6, 'rgba(255,220,80,0.0)');
    g.addColorStop(1, 'rgba(160,40,10,0.35)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    for (var x = 0; x < CELL; x += 16) {
      ctx.fillStyle = 'rgba(90,30,0,0.38)'; ctx.fillRect(x, 0, 3, CELL);
      ctx.fillStyle = 'rgba(255,240,180,0.28)'; ctx.fillRect(x + 6, 0, 4, CELL);
      ctx.fillStyle = 'rgba(90,30,0,0.12)'; ctx.fillRect(x + 11, 0, 3, CELL);
    }
    var rnd = scatter(619);
    for (var i = 0; i < 14; i++) {
      ctx.fillStyle = 'rgba(90,50,20,' + (0.25 + rnd() * 0.3) + ')';
      ctx.beginPath(); ctx.ellipse(rnd() * CELL, rnd() * CELL, 2 + rnd() * 3, 1.5 + rnd() * 2, rnd() * 3, 0,
                                   Math.PI * 2); ctx.fill();
    }
  });

  // a cocoa bean: the crease down its middle
  painter('ea25_bean', function (ctx) {
    ctx.fillStyle = 'rgba(255,220,200,0.15)'; ctx.fillRect(0, 0, CELL, 50);
    ctx.strokeStyle = 'rgba(30,10,0,0.55)'; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(8, 64); ctx.quadraticCurveTo(64, 54, 120, 64); ctx.stroke();
  });

  // a bonnet of wrappers: foil squares in every colour, smoothed flat and
  // overlapping, every one still a bit crinkled
  painter('ea25_wrappers', function (ctx) {
    var rnd = scatter(631);
    var foils = ['#c8202e', '#3a72d0', '#2f9e5c', '#f0be2c', '#a050d0', '#ec4aa0', '#d8d8e0', '#ff8a2a'];
    for (var i = 0; i < 34; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, w = 22 + rnd() * 20, h = 18 + rnd() * 18, a = (rnd() - 0.5) * 0.9;
      var c = foils[Math.floor(rnd() * foils.length)];
      around(ctx, x, y, function (g) {
        g.rotate(a);
        g.fillStyle = c; g.fillRect(-w / 2, -h / 2, w, h);
        g.fillStyle = 'rgba(255,255,255,0.28)';
        g.beginPath(); g.moveTo(-w / 2, -h / 2); g.lineTo(w * 0.1, -h / 2); g.lineTo(-w / 2, h * 0.2); g.fill();
        g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 1;
        g.beginPath(); g.moveTo(-w / 2 + 3, 0); g.lineTo(w / 2 - 4, -3); g.moveTo(0, -h / 2 + 2);
        g.lineTo(3, h / 2 - 2); g.stroke();
      });
    }
  });

  // the fountain's brand plate
  painter('ea25_fountain', function (ctx) {
    ctx.fillStyle = '#2a2420'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#c8c8d0'; ctx.lineWidth = 4; ctx.strokeRect(6, 18, 116, 92);
    ea25Words(ctx, 'CASCADE', 48, 30, '#f0be2c');
    ea25Words(ctx, 'CHOCOLATE FOUNTAIN', 74, 14, '#e8e8f0', 'Verdana, sans-serif');
    ea25Words(ctx, 'DO NOT LICK', 96, 12, '#ff6a5a', 'Verdana, sans-serif');
  });

  // a chocolate flake: crumbly ribbons folded on themselves
  painter('ea25_flake', function (ctx) {
    var rnd = scatter(641);
    for (var y = 0; y < CELL; y += 5) {
      ctx.strokeStyle = (y / 5) % 2 ? 'rgba(255,220,180,0.30)' : 'rgba(30,10,0,0.45)';
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(0, y);
      for (var x = 0; x <= CELL; x += 8) ctx.lineTo(x, y + (rnd() - 0.5) * 4);
      ctx.stroke();
    }
  });

  // the chocolatier's whites: a double-breasted front, two rows of knotted
  // buttons, a breast pocket with a thermometer in it, the shop's name, and
  // a chocolate handprint on the side
  painter('ea25_chefcoat', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.06)'; ctx.fillRect(92, 0, 6, CELL);
    ctx.strokeStyle = 'rgba(0,0,0,0.22)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(92, 0); ctx.lineTo(92, CELL); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(30, 10); ctx.quadraticCurveTo(64, 20, 98, 10); ctx.stroke();
    for (var y = 26; y < CELL; y += 24) {
      [46, 80].forEach(function (x) {
        ctx.fillStyle = '#5a3018'; ctx.beginPath(); ctx.arc(x, y, 4.5, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = 'rgba(255,220,180,0.4)'; ctx.beginPath(); ctx.arc(x - 1.5, y - 1.5, 1.6, 0, Math.PI * 2); ctx.fill();
      });
    }
    // the breast pocket, the thermometer and a pencil
    ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 1.5; ctx.strokeRect(100, 30, 22, 18);
    ctx.fillStyle = '#c8c8d0'; ctx.fillRect(104, 18, 3, 14);
    ctx.fillStyle = '#c8202e'; ctx.beginPath(); ctx.arc(105.5, 18, 3, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#f0be2c'; ctx.fillRect(113, 22, 3, 10);
    // the name, stitched in brown over the left breast
    ctx.save(); ctx.translate(16, 40); ctx.rotate(-0.08);
    ctx.fillStyle = '#5a3018'; ctx.font = 'italic bold 9px Georgia, serif'; ctx.textAlign = 'center';
    ctx.fillText('Choc-o-', 0, 0); ctx.fillText('Lock', 0, 10); ctx.restore();
    // the handprint
    ctx.fillStyle = 'rgba(90,48,24,0.75)';
    ctx.beginPath(); ctx.ellipse(110, 96, 9, 11, 0.2, 0, Math.PI * 2); ctx.fill();
    [[-8, -15, -0.5], [-2, -19, -0.2], [5, -19, 0.1], [11, -14, 0.4], [-14, -2, -1.2]].forEach(function (f) {
      ctx.beginPath(); ctx.ellipse(110 + f[0], 96 + f[1], 2.8, 6.5, f[2], 0, Math.PI * 2); ctx.fill();
    });
  });

  // houndstooth: the broken check, woven -- four dark threads and four light
  // each way in a two-over-two twill, which is what makes the teeth
  painter('ea25_houndstooth', function (ctx) {
    var u = 2;
    for (var i = 0; i < CELL / u; i++) {
      for (var j = 0; j < CELL / u; j++) {
        var warp = (i + j) % 4 < 2;
        var dark = warp ? (j % 8) < 4 : (i % 8) < 4;
        if (dark) { ctx.fillStyle = 'rgba(20,18,16,0.88)'; ctx.fillRect(j * u, i * u, u, u); }
      }
    }
  });

  // a belt tooled with cocoa beans, nose to tail
  painter('ea25_cocoabean', function (ctx) {
    ctx.fillStyle = '#7a4626'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(0, 0, CELL, 10); ctx.fillRect(0, CELL - 10, CELL, 10);
    ctx.strokeStyle = 'rgba(255,220,180,0.35)'; ctx.setLineDash([4, 4]); ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(0, 16); ctx.lineTo(CELL, 16); ctx.moveTo(0, CELL - 16); ctx.lineTo(CELL, CELL - 16);
    ctx.stroke(); ctx.setLineDash([]);
    for (var x = 16; x < CELL; x += 32) {
      ctx.fillStyle = '#4a2416';
      ctx.beginPath(); ctx.ellipse(x, 64, 13, 22, 0.25, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,220,180,0.25)';
      ctx.beginPath(); ctx.ellipse(x - 4, 56, 4, 9, 0.25, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = 'rgba(20,8,0,0.7)'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(x - 4, 44); ctx.quadraticCurveTo(x + 2, 64, x + 4, 84); ctx.stroke();
    }
  });

  // the Sharing Bar's sleeve: a bunny, the name, MILK
  painter('ea25_barlabel', function (ctx) {
    ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.fillRect(0, 0, CELL, 20);
    ctx.fillStyle = '#f0be2c'; ctx.fillRect(0, 96, CELL, 8);
    ea25Words(ctx, 'SHARING', 34, 26, '#ffffff');
    ea25Words(ctx, 'BAR', 62, 30, '#f0be2c');
    ea25Words(ctx, 'MILK  •  FAMILY SIZE', 86, 11, '#ffffff', 'Verdana, sans-serif');
    ctx.fillStyle = '#ffffff';
    ctx.beginPath(); ctx.ellipse(108, 118, 8, 6, 0, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(104, 108, 2, 6, -0.2, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(111, 108, 2, 6, 0.2, 0, Math.PI * 2); ctx.fill();
  });

  // @@ ea25 painters go above this line @@

  // -- 2026, the Gilded Egg Gala: enamel, gold, pearls and the ballroom

  // guilloche under enamel: engine-turned waves catching the light through
  // the colour, and a gold trellis over it with a diamond at every crossing
  painter('ea26_guilloche', function (ctx) {
    for (var y = -8; y < CELL + 8; y += 4) {
      ctx.strokeStyle = (y / 4) % 2 ? 'rgba(255,255,255,0.16)' : 'rgba(0,0,40,0.12)';
      ctx.lineWidth = 2;
      ctx.beginPath();
      for (var x = 0; x <= CELL; x += 4) ctx.lineTo(x, y + Math.sin(x / 128 * Math.PI * 4) * 4);
      ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(240,200,80,0.85)'; ctx.lineWidth = 2;
    for (var k = -CELL; k < CELL * 2; k += 32) {
      ctx.beginPath(); ctx.moveTo(k, 0); ctx.lineTo(k + CELL, CELL); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(k + CELL, 0); ctx.lineTo(k, CELL); ctx.stroke();
    }
    for (var gy = 0; gy <= CELL; gy += 32) {
      for (var gx = 0; gx <= CELL; gx += 32) {
        ctx.fillStyle = '#f0c850'; ctx.beginPath(); ctx.arc(gx, gy, 3.4, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(gx - 0.8, gy - 0.8, 1.4, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,0.85)';
        ctx.beginPath(); ctx.arc(gx + 16, gy + 16, 1.6, 0, Math.PI * 2); ctx.fill();
      }
    }
  });

  // the coach window: the curtains drawn back, candlelight and a chandelier
  // inside
  painter('ea26_window', function (ctx) {
    var g = ctx.createRadialGradient(64, 60, 6, 64, 64, 70);
    g.addColorStop(0, '#fff2c0'); g.addColorStop(1, '#c88a3a');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#ffffff';
    for (var k = 0; k < 5; k++) { ctx.beginPath(); ctx.arc(40 + k * 12, 50, 3, 0, Math.PI * 2); ctx.fill(); }
    ctx.strokeStyle = '#a87a2a'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(64, 20); ctx.lineTo(64, 40); ctx.moveTo(40, 52); ctx.quadraticCurveTo(64, 70, 88, 52); ctx.stroke();
    ctx.fillStyle = '#7a1028';
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(40, 0); ctx.quadraticCurveTo(26, 64, 34, 128); ctx.lineTo(0, 128); ctx.fill();
    ctx.beginPath(); ctx.moveTo(128, 0); ctx.lineTo(88, 0); ctx.quadraticCurveTo(102, 64, 94, 128); ctx.lineTo(128, 128); ctx.fill();
    ctx.fillStyle = '#e8b830'; ctx.fillRect(22, 70, 18, 6); ctx.fillRect(88, 70, 18, 6);
    ctx.fillStyle = 'rgba(255,255,255,0.35)';
    ctx.beginPath(); ctx.moveTo(44, 8); ctx.lineTo(60, 8); ctx.lineTo(44, 40); ctx.closePath(); ctx.fill();
  });

  // the Grand Duchess's crest on the coach door: a crowned egg in a laurel
  painter('ea26_crest', function (ctx) {
    ctx.translate(64, 66);
    ctx.strokeStyle = '#f0c850'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(0, 4, 40, Math.PI * 0.62, Math.PI * 1.38 + Math.PI * 0.0, false); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, 4, 40, -Math.PI * 0.38, Math.PI * 0.38); ctx.stroke();
    ctx.fillStyle = '#f0c850';
    for (var k = 0; k < 7; k++) {
      [-1, 1].forEach(function (s) {
        var a = Math.PI / 2 + s * (0.3 + k * 0.17);
        ctx.save(); ctx.translate(Math.cos(a) * 40, 4 + Math.sin(a) * 40); ctx.rotate(a + s * 0.9);
        ctx.beginPath(); ctx.ellipse(0, 0, 8, 3.4, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore();
      });
    }
    ctx.fillStyle = '#2a4ab8';
    ctx.beginPath(); ctx.ellipse(0, 8, 18, 24, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#f0c850'; ctx.lineWidth = 3; ctx.stroke();
    ctx.beginPath(); ctx.moveTo(-17, 2); ctx.lineTo(17, 2); ctx.moveTo(-16, 16); ctx.lineTo(16, 16); ctx.stroke();
    ctx.fillStyle = '#f0c850';
    ctx.beginPath(); ctx.moveTo(-16, -18); ctx.lineTo(-16, -32); ctx.lineTo(-8, -24); ctx.lineTo(0, -36);
    ctx.lineTo(8, -24); ctx.lineTo(16, -32); ctx.lineTo(16, -18); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#d01840'; ctx.beginPath(); ctx.arc(0, -26, 3, 0, Math.PI * 2); ctx.fill();
  });

  painter('stencil_ea26', stencil({ top: 'GILDED EGG', bottom: 'GALA  2026', icon: 'faberge',
                                    ink: 'rgba(40,30,70,0.85)', font: 'Georgia, serif',
                                    frame: 'round' }));

  // gold filigree: scrolls of wire, curling off one another, with beads
  painter('ea26_filigree', function (ctx) {
    ctx.strokeStyle = 'rgba(90,50,0,0.45)'; ctx.lineWidth = 2; ctx.lineCap = 'round';
    for (var x = 0; x < CELL; x += 32) {
      for (var y = 0; y < CELL; y += 32) {
        var s = ((x + y) / 32) % 2 ? 1 : -1;
        ctx.beginPath();
        for (var t = 0; t <= 1.0001; t += 0.05) {
          var a = t * Math.PI * 3.2, r = 2 + t * 11;
          ctx[t ? 'lineTo' : 'moveTo'](x + 16 + Math.cos(a) * r * s, y + 16 + Math.sin(a) * r);
        }
        ctx.stroke();
        ctx.fillStyle = 'rgba(255,250,220,0.75)';
        ctx.beginPath(); ctx.arc(x + 2, y + 2, 2, 0, Math.PI * 2); ctx.fill();
      }
    }
    ctx.strokeStyle = 'rgba(255,250,220,0.35)'; ctx.lineWidth = 1;
    for (x = 0; x < CELL; x += 32) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, CELL); ctx.stroke();
    }
  });

  // enamelled feathers: scales of colour, each with a gold quill line
  painter('ea26_feathers', function (ctx) {
    for (var row = 0; row < 11; row++) {
      for (var x = -10; x < CELL + 10; x += 20) {
        var cx = x + (row % 2 ? 10 : 0), cy = row * 12 + 4;
        ctx.fillStyle = row % 3 ? 'rgba(255,255,255,0.18)' : 'rgba(0,20,60,0.14)';
        ctx.beginPath(); ctx.ellipse(cx, cy, 10, 12, 0, 0, Math.PI); ctx.fill();
        ctx.strokeStyle = 'rgba(240,200,80,0.8)'; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.ellipse(cx, cy, 10, 12, 0, 0, Math.PI); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx, cy + 10); ctx.stroke();
      }
    }
  });

  // a velvet crown braided in gold: a cross of braid, a rosette
  painter('ea26_braid', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.12)';
    for (var k = 0; k < CELL; k += 3) ctx.fillRect(0, k, CELL, 1);
    ctx.strokeStyle = '#e8b830'; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.moveTo(64, 0); ctx.lineTo(64, 128); ctx.moveTo(0, 64); ctx.lineTo(128, 64); ctx.stroke();
    ctx.strokeStyle = 'rgba(90,50,0,0.6)'; ctx.lineWidth = 1;
    for (var t = 2; t < 128; t += 5) {
      ctx.beginPath(); ctx.moveTo(61, t); ctx.lineTo(67, t + 3); ctx.moveTo(t, 61); ctx.lineTo(t + 3, 67); ctx.stroke();
    }
    ctx.fillStyle = '#e8b830'; ctx.beginPath(); ctx.arc(64, 64, 10, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#d01840'; ctx.beginPath(); ctx.arc(64, 64, 4, 0, Math.PI * 2); ctx.fill();
  });

  // pearlwork on velvet: rows of seed pearls in arches, gold thread between
  painter('ea26_pearlwork', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.10)';
    for (var k = 0; k < CELL; k += 3) ctx.fillRect(0, k, CELL, 1);
    ctx.strokeStyle = 'rgba(232,184,48,0.85)'; ctx.lineWidth = 1.6;
    for (var x = 0; x < CELL; x += 32) {
      ctx.beginPath(); ctx.arc(x + 16, 40, 14, Math.PI, 0); ctx.stroke();
      ctx.beginPath(); ctx.arc(x + 16, 100, 14, Math.PI, 0); ctx.stroke();
    }
    for (x = 0; x < CELL; x += 32) {
      [40, 100].forEach(function (cy) {
        for (var a = 0; a <= 8; a++) {
          var t = Math.PI + a * Math.PI / 8;
          ctx.fillStyle = '#f8f4ea';
          ctx.beginPath(); ctx.arc(x + 16 + Math.cos(t) * 18, cy + Math.sin(t) * 18, 2.4, 0, Math.PI * 2); ctx.fill();
        }
        ctx.fillStyle = '#f8f4ea'; ctx.beginPath(); ctx.arc(x + 16, cy - 2, 4, 0, Math.PI * 2); ctx.fill();
      });
    }
    for (x = 0; x < CELL; x += 6) {
      ctx.fillStyle = '#f8f4ea';
      ctx.beginPath(); ctx.arc(x + 3, 62, 2, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(x + 3, 122, 2, 0, Math.PI * 2); ctx.fill();
    }
  });

  // a little lake of aquamarine: ripples and a glint of the chandelier
  painter('ea26_water', function (ctx) {
    ctx.translate(64, 64);
    for (var r = 8; r < 64; r += 8) {
      ctx.strokeStyle = r % 16 ? 'rgba(255,255,255,0.30)' : 'rgba(0,60,80,0.20)';
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.ellipse(0, 0, r, r * 0.9, 0, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.fillStyle = 'rgba(255,255,255,0.5)';
    ctx.beginPath(); ctx.ellipse(-24, -20, 10, 4, -0.5, 0, Math.PI * 2); ctx.fill();
  });

  // a single enamelled quill feather: the vane in shades, a gold shaft
  painter('ea26_quill', function (ctx) {
    for (var y = 0; y < CELL; y += 6) {
      ctx.strokeStyle = (y / 6) % 2 ? 'rgba(255,255,255,0.22)' : 'rgba(0,10,40,0.18)';
      ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(64, y + 6); ctx.lineTo(0, y - 8); ctx.moveTo(64, y + 6); ctx.lineTo(128, y - 8); ctx.stroke();
    }
    ctx.fillStyle = '#e8b830'; ctx.fillRect(61, 0, 6, CELL);
    ctx.fillStyle = 'rgba(232,184,48,0.6)'; ctx.fillRect(0, 0, 4, CELL); ctx.fillRect(124, 0, 4, CELL);
  });

  // the court tunic's front: gold buttons, the pale blue sash shoulder to
  // hip, and the star of the Order of the Golden Egg
  painter('ea26_tunic', function (ctx) {
    ctx.strokeStyle = 'rgba(232,184,48,0.9)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(40, 4); ctx.quadraticCurveTo(64, 16, 88, 4); ctx.stroke();
    for (var y = 22; y < CELL; y += 18) {
      ctx.fillStyle = '#e8b830'; ctx.beginPath(); ctx.arc(64, y, 3.6, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.beginPath(); ctx.arc(63, y - 1, 1.3, 0, Math.PI * 2); ctx.fill();
    }
    ctx.save(); ctx.translate(64, 64); ctx.rotate(-0.72);
    ctx.fillStyle = '#9fc8f0'; ctx.fillRect(-100, -11, 200, 22);
    ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.fillRect(-100, -11, 200, 4);
    ctx.fillStyle = '#e8b830'; ctx.fillRect(-100, -13, 200, 2); ctx.fillRect(-100, 11, 200, 2);
    ctx.restore();
    // the star of the order, an egg in its heart
    ctx.save(); ctx.translate(30, 46);
    ctx.fillStyle = '#f0f0f8';
    for (var k = 0; k < 8; k++) {
      ctx.rotate(Math.PI / 4);
      ctx.beginPath(); ctx.moveTo(0, -16); ctx.lineTo(4, 0); ctx.lineTo(-4, 0); ctx.closePath(); ctx.fill();
    }
    ctx.fillStyle = '#e8b830'; ctx.beginPath(); ctx.arc(0, 0, 7, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#b8203a'; ctx.beginPath(); ctx.ellipse(0, 0, 4, 5.4, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  });

  // a velvet belt set with cabochons in gold collets
  painter('ea26_jewels', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.12)';
    for (var k = 0; k < CELL; k += 3) ctx.fillRect(0, k, CELL, 1);
    ctx.fillStyle = '#e8b830'; ctx.fillRect(0, 8, CELL, 6); ctx.fillRect(0, CELL - 14, CELL, 6);
    var stones = ['#d01840', '#1f9a6a', '#2a5ad8', '#8a4ad0'];
    for (var x = 16, n = 0; x < CELL; x += 32, n++) {
      ctx.fillStyle = '#e8b830'; ctx.beginPath(); ctx.ellipse(x, 64, 13, 17, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = stones[n % 4]; ctx.beginPath(); ctx.ellipse(x, 64, 9, 13, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.beginPath(); ctx.ellipse(x - 3, 58, 3, 4, -0.4, 0, Math.PI * 2); ctx.fill();
    }
  });

  // the fan's leaf: a ballroom scene in a cartouche, flowers either side
  painter('ea26_fanleaf', function (ctx) {
    ctx.fillStyle = 'rgba(232,184,48,0.85)'; ctx.fillRect(0, 0, CELL, 6); ctx.fillRect(0, CELL - 6, CELL, 6);
    ctx.fillStyle = '#9fc8f0'; ctx.beginPath(); ctx.ellipse(64, 64, 34, 40, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#e8b830'; ctx.lineWidth = 3; ctx.stroke();
    ctx.fillStyle = '#2a4ab8'; ctx.beginPath(); ctx.ellipse(56, 82, 10, 20, -0.15, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#e88aa8'; ctx.beginPath(); ctx.ellipse(72, 84, 12, 18, 0.15, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#f6d8c0'; ctx.beginPath(); ctx.arc(57, 58, 5, 0, Math.PI * 2); ctx.arc(71, 62, 5, 0, Math.PI * 2); ctx.fill();
    [[18, 30, '#d01840'], [110, 30, '#d01840'], [22, 96, '#8a4ad0'], [106, 96, '#8a4ad0']].forEach(function (f) {
      ctx.fillStyle = f[2];
      for (var p = 0; p < 5; p++) {
        var a = p * Math.PI * 2 / 5;
        ctx.beginPath(); ctx.arc(f[0] + Math.cos(a) * 6, f[1] + Math.sin(a) * 6, 4.5, 0, Math.PI * 2); ctx.fill();
      }
      ctx.fillStyle = '#e8b830'; ctx.beginPath(); ctx.arc(f[0], f[1], 3, 0, Math.PI * 2); ctx.fill();
    });
  });

  // @@ ea26 painters go above this line @@

  // @@ easter painters go above this line @@

  /* ----------------------------------------------------------- Fourth of July
     The decals of the Fourth of July crates, 2022 to 2026. */
  // a five-pointed star at (x, y), radius r, for the July painters
  function jlStar(ctx, x, y, r, colour, rot) {
    ctx.save(); ctx.translate(x, y); if (rot) ctx.rotate(rot);
    ctx.fillStyle = colour; star(ctx, r, 5); ctx.restore();
  }

  // the flag itself, across the whole cell: thirteen stripes, a canton of stars
  painter('jl_flag', function (ctx) {
    for (var k = 0; k < 13; k++) {
      ctx.fillStyle = k % 2 ? '#f4f6f8' : '#c8202f';
      ctx.fillRect(0, k * CELL / 13, CELL, CELL / 13 + 0.5);
    }
    ctx.fillStyle = '#22306e'; ctx.fillRect(0, 0, 56, 69);
    for (var row = 0; row < 9; row++) {
      for (var col = 0; col < (row % 2 ? 5 : 6); col++) {
        jlStar(ctx, 5 + col * 9.4 + (row % 2 ? 4.7 : 0), 5 + row * 7.4, 2.6, '#ffffff');
      }
    }
  });

  /* the flag hung as a cape: stripes running down, the stars at the top
     left as you look at the wearer's back (a cape's UVs run from its
     collar down and from its own left, so that corner is the cell's
     bottom right) */
  painter('jl_flagcape', function (ctx) {
    for (var k = 0; k < 13; k++) {
      ctx.fillStyle = k % 2 ? '#f4f6f8' : '#c8202f';
      ctx.fillRect(k * CELL / 13, 0, CELL / 13 + 0.5, CELL);
    }
    ctx.fillStyle = '#22306e'; ctx.fillRect(59, 72, 69, 56);
    for (var row = 0; row < 6; row++) {
      for (var col = 0; col < 7; col++) {
        jlStar(ctx, 65 + col * 9.4 - (row % 2 ? 4 : 0), 78 + row * 9, 3, '#ffffff');
      }
    }
  });

  // red stripes running up a white crown (Uncle Sam's hat)
  painter('jl_vstripes', function (ctx) {
    ctx.fillStyle = '#f4f6f8'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#c8202f';
    for (var x = 0; x < CELL; x += 16) ctx.fillRect(x, 0, 8, CELL);
  });

  // stripes running round: a belt, a ribbon
  painter('jl_hstripes', function (ctx) {
    for (var y = 0; y < CELL; y += 32) {
      ctx.fillStyle = '#c8202f'; ctx.fillRect(0, y, CELL, 16);
      ctx.fillStyle = '#f4f6f8'; ctx.fillRect(0, y + 16, CELL, 16);
    }
  });

  // a hatband of three stripes: red, white and blue
  painter('jl_bandstripe', function (ctx) {
    ctx.fillStyle = '#c8202f'; ctx.fillRect(0, 0, CELL, 43);
    ctx.fillStyle = '#f4f6f8'; ctx.fillRect(0, 43, CELL, 42);
    ctx.fillStyle = '#22306e'; ctx.fillRect(0, 85, CELL, 43);
  });

  // a row of white stars on whatever band they are printed on
  painter('jl_starband', function (ctx) {
    for (var k = 0; k < 5; k++) jlStar(ctx, 13 + k * 25.6, 64, 13, '#ffffff');
  });

  // little white stars scattered over a cloth (shorts, brims, caps)
  painter('jl_starsprinkle', function (ctx) {
    var rnd = scatter(211);
    for (var k = 0; k < 16; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 4 + rnd() * 4, a = rnd();
      around(ctx, x, y, function (g) { g.rotate(a); g.fillStyle = 'rgba(255,255,255,0.92)'; star(g, r, 5); });
    }
  });

  // oak staves running up a keg: seams, grain and the odd knot
  painter('jl_staves', function (ctx) {
    var rnd = scatter(223);
    for (var s = 0; s < 8; s++) {
      var x = s * 16;
      ctx.fillStyle = s % 2 ? 'rgba(0,0,0,0.08)' : 'rgba(255,255,255,0.06)';
      ctx.fillRect(x, 0, 16, CELL);
      ctx.strokeStyle = 'rgba(40,22,10,0.20)'; ctx.lineWidth = 1;
      for (var g = 0; g < 3; g++) {
        var gx = x + 3 + rnd() * 10;
        ctx.beginPath(); ctx.moveTo(gx, 0);
        ctx.bezierCurveTo(gx + rnd() * 4 - 2, 40, gx + rnd() * 4 - 2, 90, gx, CELL); ctx.stroke();
      }
      ctx.fillStyle = 'rgba(30,16,6,0.55)'; ctx.fillRect(x + 15, 0, 1.5, CELL);
      if (rnd() > 0.7) {
        ctx.fillStyle = 'rgba(40,20,8,0.45)';
        ctx.beginPath(); ctx.ellipse(x + 8, rnd() * CELL, 2, 4, 0, 0, Math.PI * 2); ctx.fill();
      }
    }
  });

  // woven straw for a boater
  painter('jl_straw', function (ctx) {
    for (var y = 0; y < CELL; y += 8) {
      for (var x = 0; x < CELL; x += 8) {
        ctx.fillStyle = ((x + y) / 8) % 2 ? 'rgba(120,80,20,0.20)' : 'rgba(255,255,255,0.14)';
        ctx.fillRect(x, y, 8, 4);
        ctx.fillStyle = 'rgba(90,60,20,0.18)'; ctx.fillRect(x, y + 4, 8, 1);
      }
    }
  });

  // a fireworks box: bursts and stars all over red card
  painter('jl_fwbox', function (ctx) {
    var rnd = scatter(227);
    for (var k = 0; k < 7; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 8 + rnd() * 10;
      var c = ['#f5c518', '#ffffff', '#4f86ff'][k % 3];
      around(ctx, x, y, function (g) {
        g.strokeStyle = c; g.lineWidth = 2; g.lineCap = 'round';
        for (var a = 0; a < 8; a++) {
          var t = a * Math.PI / 4;
          g.beginPath(); g.moveTo(Math.cos(t) * r * 0.35, Math.sin(t) * r * 0.35);
          g.lineTo(Math.cos(t) * r, Math.sin(t) * r); g.stroke();
        }
      });
    }
  });

  // the label on the front of a box of fireworks
  painter('jl_assortment', function (ctx) {
    ctx.fillStyle = '#f5c518'; ctx.fillRect(4, 8, 120, 112);
    ctx.strokeStyle = '#c8202f'; ctx.lineWidth = 4; ctx.strokeRect(8, 12, 112, 104);
    ctx.fillStyle = '#c8202f';
    for (var a = 0; a < 12; a++) {
      var t = a * Math.PI / 6;
      ctx.beginPath(); ctx.moveTo(64, 56);
      ctx.lineTo(64 + Math.cos(t - 0.12) * 30, 56 + Math.sin(t - 0.12) * 30);
      ctx.lineTo(64 + Math.cos(t + 0.12) * 30, 56 + Math.sin(t + 0.12) * 30); ctx.fill();
    }
    jlStar(ctx, 64, 56, 12, '#22306e');
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#22306e';
    ctx.font = 'bold 15px Verdana, sans-serif'; ctx.fillText('FAMILY', 64, 24);
    ctx.font = 'bold 12px Verdana, sans-serif'; ctx.fillText('ASSORTMENT', 64, 94);
    ctx.font = 'bold 9px Verdana, sans-serif'; ctx.fillStyle = '#c8202f';
    ctx.fillText('36 SHOTS - STAND BACK', 64, 108);
  });

  // a ground spinner's face: a tight yellow coil on red paper
  painter('jl_coil', function (ctx) {
    ctx.strokeStyle = '#f5c518'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath();
    for (var t = 0; t < 1; t += 0.005) {
      var a = t * Math.PI * 9, r = 6 + t * 52;
      ctx[t ? 'lineTo' : 'moveTo'](64 + Math.cos(a) * r, 64 + Math.sin(a) * r);
    }
    ctx.stroke();
    jlStar(ctx, 64, 64, 9, '#ffffff');
  });

  // XXX on a keg: the old mark for black powder
  painter('jl_xxx', function (ctx) {
    ctx.fillStyle = '#2a1a10'; ctx.font = 'bold 54px Georgia, serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('XXX', 64, 60);
    ctx.font = 'bold 16px Georgia, serif'; ctx.fillText('POWDER', 64, 104);
  });

  // a tank top's front: a big striped star and the year
  painter('jl_tee_spangled', function (ctx) {
    ctx.save(); ctx.translate(64, 56);
    ctx.beginPath();
    for (var i = 0; i < 10; i++) {
      var r = i % 2 ? 19 : 44, a = (i / 10) * Math.PI * 2 - Math.PI / 2;
      ctx[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r);
    }
    ctx.closePath(); ctx.save(); ctx.clip();
    for (var k = -50; k < 50; k += 12) {
      ctx.fillStyle = '#c8202f'; ctx.fillRect(-50, k, 100, 6);
      ctx.fillStyle = '#f4f6f8'; ctx.fillRect(-50, k + 6, 100, 6);
    }
    ctx.fillStyle = '#22306e'; ctx.fillRect(-50, -50, 50, 46);
    ctx.restore();
    ctx.strokeStyle = '#22306e'; ctx.lineWidth = 3; ctx.stroke();
    ctx.restore();
    ctx.fillStyle = '#22306e'; ctx.font = 'bold 15px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.fillText('JULY 4  2022', 64, 120);
  });

  painter('stencil_jl22', stencil({ top: 'STAR-SPANGLED', bottom: 'BLAST  1st 2022', icon: 'spangle',
                                    ink: 'rgba(34,48,110,0.92)', frame: 'box', size: 14,
                                    size2: 12, colour: true }));
  /* --- 2023, the Backyard Cookout --- */
  // red gingham: the picnic blanket, the tablecloth, the scrunchie
  painter('jl_gingham', function (ctx) {
    ctx.fillStyle = '#f6f1e3'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(196,40,28,0.55)';
    for (var k = 0; k < CELL; k += 32) { ctx.fillRect(k, 0, 16, CELL); ctx.fillRect(0, k, CELL, 16); }
    ctx.fillStyle = 'rgba(160,20,14,0.5)';
    for (var x = 0; x < CELL; x += 32) for (var y = 0; y < CELL; y += 32) ctx.fillRect(x, y, 16, 16);
  });

  // a watermelon's rind: dark wavy stripes on green
  painter('jl_melon', function (ctx) {
    ctx.fillStyle = 'rgba(16,52,16,0.75)';
    for (var x = 0; x < CELL; x += 21.33) {
      ctx.beginPath(); ctx.moveTo(x, 0);
      for (var y = 0; y <= CELL; y += 8) ctx.lineTo(x + Math.sin(y * 0.15 + x) * 3, y);
      for (y = CELL; y >= 0; y -= 8) ctx.lineTo(x + 8 + Math.sin(y * 0.15 + x + 1) * 3, y);
      ctx.closePath(); ctx.fill();
    }
  });

  // a corn cob: rows of fat yellow kernels
  painter('jl_kernels', function (ctx) {
    ctx.fillStyle = '#c99a10'; ctx.fillRect(0, 0, CELL, CELL);
    for (var row = 0; row < 12; row++) {
      for (var col = 0; col < 10; col++) {
        var x = col * 12.8 + (row % 2 ? 6.4 : 0), y = row * 10.67 + 5;
        around(ctx, x, y, function (g) {
          g.fillStyle = '#ffd84a'; g.beginPath(); g.ellipse(0, 0, 5.4, 4.6, 0, 0, Math.PI * 2); g.fill();
          g.fillStyle = 'rgba(255,255,255,0.5)'; g.beginPath(); g.arc(-1.6, -1.4, 1.4, 0, Math.PI * 2); g.fill();
        });
      }
    }
  });

  // a patty's edge: browned, bumpy, a char line or two
  painter('jl_patty', function (ctx) {
    var rnd = scatter(229);
    for (var k = 0; k < 160; k++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(255,190,140,0.18)' : 'rgba(20,8,4,0.30)';
      ctx.beginPath(); ctx.arc(rnd() * CELL, rnd() * CELL, 1 + rnd() * 2.5, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = 'rgba(20,8,4,0.55)';
    for (var x = 8; x < CELL; x += 24) ctx.fillRect(x, 0, 5, CELL);
  });

  // a lawn: blades of grass, light over dark
  painter('jl_grass', function (ctx) {
    var rnd = scatter(233);
    ctx.lineCap = 'round';
    for (var k = 0; k < 220; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, h = 5 + rnd() * 8, lean = (rnd() - 0.5) * 5;
      ctx.strokeStyle = rnd() > 0.5 ? 'rgba(170,240,120,0.45)' : 'rgba(10,50,10,0.35)';
      ctx.lineWidth = 1.5;
      around(ctx, x, y, function (g) { g.beginPath(); g.moveTo(0, 0); g.lineTo(lean, -h); g.stroke(); });
    }
  });

  // the pleats of a chef's toque
  painter('jl_pleats', function (ctx) {
    for (var x = 0; x < CELL; x += 16) {
      var g = ctx.createLinearGradient(x, 0, x + 16, 0);
      g.addColorStop(0, 'rgba(0,0,0,0.14)'); g.addColorStop(0.5, 'rgba(255,255,255,0.10)');
      g.addColorStop(1, 'rgba(0,0,0,0.14)');
      ctx.fillStyle = g; ctx.fillRect(x, 0, 16, CELL);
    }
  });

  // the toque's band, lettered
  painter('jl_grillband', function (ctx) {
    ctx.fillStyle = '#c4281c'; ctx.fillRect(0, 34, CELL, 60);
    ctx.fillStyle = '#f6f1e3'; ctx.font = 'bold 20px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('GRILL', 64, 52); ctx.font = 'bold 15px Verdana, sans-serif';
    ctx.fillText('MASTER', 64, 76);
  });

  // a slice of lemon
  painter('jl_lemon', function (ctx) {
    ctx.fillStyle = '#f5d000'; ctx.beginPath(); ctx.arc(64, 64, 60, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#fff6c0'; ctx.beginPath(); ctx.arc(64, 64, 52, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#ffe24a';
    for (var k = 0; k < 8; k++) {
      var a = k * Math.PI / 4;
      ctx.beginPath(); ctx.moveTo(64, 64);
      ctx.arc(64, 64, 46, a + 0.08, a + Math.PI / 4 - 0.08); ctx.closePath(); ctx.fill();
    }
  });

  // lawn-chair webbing: green and white straps woven over and under
  painter('jl_webbing', function (ctx) {
    for (var k = 0; k < 8; k++) {
      ctx.fillStyle = k % 2 ? '#f4f6f8' : '#2f8a4a'; ctx.fillRect(0, k * 16 + 1, CELL, 14);
    }
    for (k = 0; k < 8; k++) {
      ctx.fillStyle = k % 2 ? 'rgba(245,197,24,0.85)' : 'rgba(244,246,248,0.85)';
      for (var r = 0; r < 8; r++) if ((r + k) % 2) ctx.fillRect(k * 16 + 1, r * 16, 14, 16);
    }
    ctx.fillStyle = 'rgba(0,0,0,0.15)';
    for (k = 0; k <= 8; k++) { ctx.fillRect(k * 16, 0, 1, CELL); ctx.fillRect(0, k * 16, CELL, 1); }
  });

  // a spatula's slots
  painter('jl_slots', function (ctx) {
    ctx.fillStyle = 'rgba(20,20,24,0.85)';
    for (var k = 0; k < 5; k++) ctx.fillRect(22 + k * 19, 20, 8, 80);
  });

  // an apron over a white tee
  painter('jl_tee_apron', function (ctx) {
    ctx.fillStyle = '#c4281c';
    ctx.beginPath(); ctx.moveTo(38, 10); ctx.lineTo(90, 10); ctx.lineTo(92, 46); ctx.lineTo(112, 56);
    ctx.lineTo(110, 128); ctx.lineTo(18, 128); ctx.lineTo(16, 56); ctx.lineTo(36, 46); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#c4281c'; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(40, 12); ctx.lineTo(24, 0); ctx.moveTo(88, 12); ctx.lineTo(104, 0); ctx.stroke();
    ctx.fillStyle = '#f6f1e3'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 13px Verdana, sans-serif'; ctx.fillText('LICENSED', 64, 64);
    ctx.font = 'bold 11px Verdana, sans-serif'; ctx.fillText('TO', 64, 80);
    ctx.font = 'bold 17px Verdana, sans-serif'; ctx.fillText('GRILL', 64, 98);
    ctx.fillStyle = 'rgba(110,30,10,0.55)';
    ctx.beginPath(); ctx.ellipse(86, 116, 9, 5, 0.4, 0, Math.PI * 2); ctx.fill();
  });

  // cut-off denim, a grass stain at the knee
  painter('jl_jorts', function (ctx) {
    var rnd = scatter(239);
    ctx.strokeStyle = 'rgba(255,255,255,0.10)'; ctx.lineWidth = 1;
    for (var k = -CELL; k < CELL; k += 4) { ctx.beginPath(); ctx.moveTo(k, 0); ctx.lineTo(k + CELL, CELL); ctx.stroke(); }
    ctx.fillStyle = 'rgba(70,140,40,0.45)';
    for (k = 0; k < 6; k++) {
      ctx.beginPath(); ctx.ellipse(40 + rnd() * 50, 90 + rnd() * 24, 10 + rnd() * 8, 5 + rnd() * 4, rnd(), 0, Math.PI * 2);
      ctx.fill();
    }
  });

  painter('stencil_jl23', stencil({ top: 'BACKYARD', bottom: 'COOKOUT  2023', icon: 'grill',
                                    ink: 'rgba(242,183,5,0.95)', frame: 'round', size2: 13,
                                    colour: true }));
  // -- 2024, Liberty Lights: punched tin, green copper and paper lanterns

  // punched tin: a dark sheet pierced in rows of stars and dots, every hole lit
  painter('jl_punchtin', function (ctx) {
    var rnd = scatter(131);
    ctx.fillStyle = '#5a6068'; ctx.fillRect(0, 0, CELL, CELL);
    for (var k = 0; k < 40; k++) {
      ctx.fillStyle = 'rgba(255,255,255,' + (0.03 + rnd() * 0.05) + ')';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 8 + rnd() * 20, 1 + rnd() * 2);
    }
    ctx.shadowColor = '#ffc94a'; ctx.shadowBlur = 5; ctx.fillStyle = '#ffe9a8';
    for (var row = 0; row < 4; row++) {
      for (var col = 0; col < 4; col++) {
        var cx = 16 + col * 32 + (row % 2 ? 16 : 0), cy = 16 + row * 32;
        if (cx > CELL) cx -= CELL;
        if ((row + col) % 2) {
          ctx.beginPath();
          for (var n = 0; n < 10; n++) {
            var a = n * Math.PI / 5 - Math.PI / 2, r = n % 2 ? 3 : 7;
            ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);
          }
          ctx.closePath(); ctx.fill();
        } else {
          for (var d = 0; d < 6; d++) {
            var b = d * Math.PI / 3;
            ctx.beginPath(); ctx.arc(cx + Math.cos(b) * 7, cy + Math.sin(b) * 7, 1.6, 0, Math.PI * 2); ctx.fill();
          }
          ctx.beginPath(); ctx.arc(cx, cy, 2, 0, Math.PI * 2); ctx.fill();
        }
      }
    }
    ctx.shadowBlur = 0;
    ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(0, 0, CELL, 3); ctx.fillRect(0, CELL - 3, CELL, 3);
  });

  // green copper: the patina, streaked and mottled
  painter('jl_verdigris', function (ctx) {
    var rnd = scatter(137);
    ctx.fillStyle = '#5fa89a'; ctx.fillRect(0, 0, CELL, CELL);
    for (var k = 0; k < 90; k++) {
      var light = rnd() > 0.5;
      ctx.fillStyle = light ? 'rgba(170,230,210,' + (0.10 + rnd() * 0.15) + ')'
        : 'rgba(40,90,80,' + (0.10 + rnd() * 0.18) + ')';
      ctx.beginPath(); ctx.ellipse(rnd() * CELL, rnd() * CELL, 3 + rnd() * 10, 2 + rnd() * 5,
                                   rnd() * 3, 0, Math.PI * 2); ctx.fill();
    }
    ctx.strokeStyle = 'rgba(30,70,60,0.25)'; ctx.lineWidth = 1;
    for (k = 0; k < 14; k++) {
      var x = rnd() * CELL;
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + rnd() * 6 - 3, CELL); ctx.stroke();
    }
  });

  // a paper lantern: pleats round it and a star printed on the front
  painter('jl_paperlantern', function (ctx) {
    ctx.fillStyle = 'rgba(255,255,255,0.0)'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(0,0,0,0.16)';
    for (var y = 6; y < CELL; y += 12) ctx.fillRect(0, y, CELL, 2);
    ctx.fillStyle = 'rgba(255,255,255,0.20)';
    for (y = 0; y < CELL; y += 12) ctx.fillRect(0, y, CELL, 3);
    ctx.fillStyle = 'rgba(255,240,200,0.85)';
    ctx.beginPath();
    for (var n = 0; n < 10; n++) {
      var a = n * Math.PI / 5 - Math.PI / 2, r = n % 2 ? 8 : 18;
      ctx.lineTo(32 + Math.cos(a) * r, 64 + Math.sin(a) * r);
    }
    ctx.closePath(); ctx.fill();
  });

  // a mason jar's label
  painter('jl_label', function (ctx) {
    ctx.fillStyle = '#f6f1e3'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#c8202f'; ctx.lineWidth = 6; ctx.strokeRect(6, 6, 116, 116);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#22306e';
    ctx.font = 'bold 22px Georgia, serif'; ctx.fillText('JULY', 64, 46);
    ctx.font = 'bold 30px Georgia, serif'; ctx.fillText('4th', 64, 82);
  });

  // the tablet: JULY IV MDCCLXXVI cut into green copper
  painter('jl_tablet', function (ctx) {
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 20px Georgia, serif';
    ctx.fillStyle = 'rgba(20,50,44,0.85)';
    ctx.fillText('JULY IV', 65, 49); ctx.fillText('MDCCLXXVI', 65, 81);
    ctx.fillStyle = 'rgba(200,245,230,0.75)';
    ctx.fillText('JULY IV', 64, 48); ctx.fillText('MDCCLXXVI', 64, 80);
    ctx.strokeStyle = 'rgba(20,50,44,0.5)'; ctx.lineWidth = 2; ctx.strokeRect(10, 20, 108, 88);
  });

  // a robe's front: the drape falling from one shoulder in deep folds
  painter('jl_tee_toga', function (ctx) {
    ctx.lineCap = 'round';
    for (var k = 0; k < 7; k++) {
      var x0 = 16 + k * 14;
      ctx.strokeStyle = 'rgba(20,60,52,0.45)'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.moveTo(x0, 0); ctx.quadraticCurveTo(x0 + 30, 60, x0 + 10, CELL); ctx.stroke();
      ctx.strokeStyle = 'rgba(190,240,225,0.30)'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(x0 + 5, 0); ctx.quadraticCurveTo(x0 + 35, 60, x0 + 15, CELL); ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(20,60,52,0.6)'; ctx.lineWidth = 8;
    ctx.beginPath(); ctx.moveTo(8, 6); ctx.quadraticCurveTo(64, 50, 120, 30); ctx.stroke();
  });

  painter('stencil_jl24', stencil({ top: 'LIBERTY', bottom: 'LIGHTS  2024', icon: 'torch',
                                    ink: 'rgba(255,201,74,0.95)', glow: '#ffc94a',
                                    font: 'Georgia, serif', frame: 'round' }));

  // -- 2025, Rocket's Red Glare: the star fort, the crew and the barrage

  // harbour water at night: long ripples catching the glare
  painter('jl25_water', function (ctx) {
    var rnd = scatter(701);
    for (var i = 0; i < 70; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, l = 8 + rnd() * 22;
      ctx.strokeStyle = rnd() > 0.7 ? 'rgba(255,140,90,0.45)' : 'rgba(255,255,255,0.22)';
      ctx.lineWidth = 1 + rnd() * 1.5;
      around(ctx, x, y, function (g) { g.beginPath(); g.moveTo(-l / 2, 0); g.quadraticCurveTo(0, -2, l / 2, 0); g.stroke(); });
    }
  });

  // the plaque over the gate
  painter('jl25_plaque', function (ctx) {
    ctx.fillStyle = '#e8dcc0'; ctx.fillRect(0, 30, CELL, 68);
    ctx.strokeStyle = '#5a3a1a'; ctx.lineWidth = 4; ctx.strokeRect(4, 34, 120, 60);
    ctx.fillStyle = '#3a2410'; ctx.font = 'bold 26px Georgia, serif'; ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    var w = ctx.measureText('FORT BLOCK').width;
    ctx.save(); ctx.translate(64, 64); ctx.scale(Math.min(1, 112 / w), 1); ctx.fillText('FORT BLOCK', 0, 0); ctx.restore();
  });

  // the magazine door: POWDER, and a no-flames sign nobody read
  painter('jl25_powder', function (ctx) {
    ctx.fillStyle = '#5a3a20'; ctx.fillRect(0, 0, CELL, CELL);
    for (var x = 0; x < CELL; x += 21) { ctx.fillStyle = 'rgba(0,0,0,0.3)'; ctx.fillRect(x, 0, 2, CELL); }
    ctx.fillStyle = '#f2d23a'; ctx.fillRect(10, 18, 108, 34);
    ctx.fillStyle = '#16171b'; ctx.font = 'bold 26px Impact, Verdana, sans-serif'; ctx.textAlign = 'center';
    ctx.textBaseline = 'middle'; ctx.fillText('POWDER', 64, 36);
    ctx.strokeStyle = '#d8282a'; ctx.lineWidth = 7;
    ctx.beginPath(); ctx.arc(64, 92, 24, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = '#ffb03a';
    ctx.beginPath(); ctx.moveTo(64, 76); ctx.quadraticCurveTo(76, 92, 64, 106); ctx.quadraticCurveTo(52, 92, 64, 76); ctx.fill();
    ctx.beginPath(); ctx.moveTo(47, 75); ctx.lineTo(81, 109); ctx.stroke();
  });

  painter('stencil_jl25', stencil({ top: "ROCKET'S RED", bottom: 'GLARE  2025', icon: 'firework',
                                    ink: 'rgba(255,90,58,0.95)', glow: '#ff5a3a',
                                    font: 'Georgia, serif', frame: 'box' }));

  // the crew's hard hat: PYRO CREW, a flame triangle, and a lot of stickers
  painter('jl25_hardhat', function (ctx) {
    ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.fillRect(0, 0, CELL, 40);
    ctx.fillStyle = '#ffffff'; ctx.fillRect(30, 58, 68, 20);
    ctx.fillStyle = '#16171b'; ctx.font = 'bold 15px Impact, Verdana, sans-serif'; ctx.textAlign = 'center';
    ctx.textBaseline = 'middle'; ctx.fillText('PYRO CREW', 64, 68);
    ctx.fillStyle = '#f2d23a';
    ctx.beginPath(); ctx.moveTo(10, 100); ctx.lineTo(24, 76); ctx.lineTo(38, 100); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#16171b'; ctx.beginPath(); ctx.moveTo(24, 82); ctx.quadraticCurveTo(30, 92, 24, 98);
    ctx.quadraticCurveTo(18, 92, 24, 82); ctx.fill();
    ctx.fillStyle = '#22306e'; ctx.beginPath(); ctx.arc(104, 92, 12, 0, Math.PI * 2); ctx.fill();
    jlStar(ctx, 104, 92, 7, '#ffffff');
    ctx.fillStyle = 'rgba(40,30,20,0.35)';
    ctx.beginPath(); ctx.ellipse(86, 30, 14, 6, 0.4, 0, Math.PI * 2); ctx.fill();
  });

  // the shako plate: an eagle over a shield, in brass relief
  painter('jl25_shakoplate', function (ctx) {
    ctx.fillStyle = 'rgba(255,240,180,0.25)'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = 'rgba(90,60,10,0.7)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(64, 30); ctx.quadraticCurveTo(30, 18, 14, 44); ctx.quadraticCurveTo(36, 40, 50, 50);
    ctx.moveTo(64, 30); ctx.quadraticCurveTo(98, 18, 114, 44); ctx.quadraticCurveTo(92, 40, 78, 50); ctx.stroke();
    ctx.fillStyle = 'rgba(90,60,10,0.55)';
    ctx.beginPath(); ctx.arc(64, 34, 8, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(46, 52); ctx.lineTo(82, 52); ctx.lineTo(82, 80); ctx.quadraticCurveTo(64, 100, 46, 80);
    ctx.closePath(); ctx.stroke();
    for (var k = 0; k < 4; k++) ctx.fillRect(50 + k * 8, 62, 4, 22);
    ctx.font = 'bold 14px Georgia, serif'; ctx.textAlign = 'center'; ctx.fillText('1812', 64, 112);
  });

  // a firework mortar tube: cardboard rings and a warning band
  painter('jl25_tube', function (ctx) {
    for (var y = 0; y < CELL; y += 10) { ctx.fillStyle = 'rgba(0,0,0,0.14)'; ctx.fillRect(0, y, CELL, 2); }
    ctx.fillStyle = 'rgba(255,255,255,0.85)'; ctx.fillRect(0, 50, CELL, 26);
    ctx.fillStyle = '#d8282a'; ctx.font = 'bold 15px Impact, Verdana, sans-serif'; ctx.textAlign = 'center';
    ctx.textBaseline = 'middle'; ctx.fillText('DANGER', 32, 63); ctx.fillText('DANGER', 96, 63);
    ctx.fillStyle = 'rgba(0,0,0,0.5)'; ctx.fillRect(0, 0, CELL, 6);
  });

  // the great garrison flag: fifteen stripes and fifteen stars, scorched at
  // the fly and holed by the night's work
  painter('jl25_garrison', function (ctx) {
    for (var k = 0; k < 15; k++) {
      ctx.fillStyle = k % 2 ? '#f4f6f8' : '#c8202f';
      ctx.fillRect(0, k * CELL / 15, CELL, CELL / 15 + 0.5);
    }
    ctx.fillStyle = '#22306e'; ctx.fillRect(0, 0, 58, 68);
    for (var row = 0; row < 5; row++) {
      for (var col = 0; col < 3; col++) {
        jlStar(ctx, 10 + col * 19 + (row % 2 ? 9 : 0), 8 + row * 13, 4.2, '#ffffff');
      }
    }
    var g = ctx.createLinearGradient(80, 0, CELL, 0);
    g.addColorStop(0, 'rgba(40,20,10,0)'); g.addColorStop(1, 'rgba(40,20,10,0.6)');
    ctx.fillStyle = g; ctx.fillRect(80, 0, 48, CELL);
    [[92, 34, 6], [70, 92, 5], [110, 70, 7]].forEach(function (h) {
      ctx.fillStyle = 'rgba(60,30,10,0.75)'; ctx.beginPath(); ctx.arc(h[0], h[1], h[2] + 3, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#16171b'; ctx.beginPath(); ctx.arc(h[0], h[1], h[2], 0, Math.PI * 2); ctx.fill();
    });
    ctx.fillStyle = '#16171b';
    ctx.beginPath(); ctx.moveTo(128, 0); ctx.lineTo(120, 12); ctx.lineTo(128, 22); ctx.lineTo(118, 40); ctx.lineTo(128, 52);
    ctx.lineTo(121, 74); ctx.lineTo(128, 90); ctx.lineTo(119, 108); ctx.lineTo(128, 128); ctx.closePath(); ctx.fill();
  });

  // the garrison coatee's front: red facings, white cross-belts and their
  // brass plate, two rows of buttons
  painter('jl25_coatee', function (ctx) {
    ctx.fillStyle = '#c8202f'; ctx.fillRect(44, 0, 40, 14);
    ctx.fillRect(40, 14, 14, CELL - 14); ctx.fillRect(74, 14, 14, CELL - 14);
    ctx.fillStyle = '#e8b830';
    for (var y = 22; y < CELL; y += 16) {
      ctx.beginPath(); ctx.arc(47, y, 3, 0, Math.PI * 2); ctx.arc(81, y, 3, 0, Math.PI * 2); ctx.fill();
    }
    ctx.save(); ctx.translate(64, 64);
    [-0.78, 0.78].forEach(function (a) {
      ctx.save(); ctx.rotate(a); ctx.fillStyle = '#f4f2ea'; ctx.fillRect(-100, -7, 200, 14);
      ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.fillRect(-100, 5, 200, 2); ctx.restore();
    });
    ctx.fillStyle = '#e8b830'; ctx.beginPath(); ctx.ellipse(0, 0, 13, 10, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(90,60,10,0.7)'; ctx.lineWidth = 2; ctx.stroke();
    ctx.restore();
  });

  // a bandolier of little firework shells in canvas loops
  painter('jl25_shells', function (ctx) {
    ctx.fillStyle = '#6a5a3a'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(0,0,0,0.2)'; for (var k = 0; k < CELL; k += 4) ctx.fillRect(0, k, CELL, 1);
    var cols = ['#c8202f', '#22306e', '#f4f6f8', '#e8b830'];
    for (var x = 8, n = 0; x < CELL; x += 20, n++) {
      ctx.fillStyle = cols[n % 4]; ctx.fillRect(x, 30, 12, 56);
      ctx.fillStyle = 'rgba(255,255,255,0.3)'; ctx.fillRect(x + 2, 30, 3, 56);
      ctx.fillStyle = '#3a3226'; ctx.fillRect(x + 5, 20, 2, 12);
      ctx.fillStyle = '#5a4a2e'; ctx.fillRect(x - 2, 48, 16, 12);
    }
  });

  // a parachute canopy: red and white gores
  painter('jl25_chute', function (ctx) {
    for (var x = 0; x < CELL; x += 16) {
      ctx.fillStyle = (x / 16) % 2 ? '#f4f6f8' : '#d8282a'; ctx.fillRect(x, 0, 16, CELL);
      ctx.fillStyle = 'rgba(0,0,0,0.15)'; ctx.fillRect(x, 0, 1, CELL);
    }
  });

  // a star shell's paper case: its stars stencilled on and a warning
  painter('jl25_shell', function (ctx) {
    ctx.fillStyle = 'rgba(255,255,255,0.12)'; ctx.fillRect(0, 0, CELL, 30);
    for (var x = 16; x < CELL; x += 32) jlStar(ctx, x, 40, 9, '#f4f6f8');
    ctx.fillStyle = '#f4f6f8'; ctx.fillRect(0, 64, CELL, 22);
    ctx.fillStyle = '#16171b'; ctx.font = 'bold 13px Impact, Verdana, sans-serif'; ctx.textAlign = 'center';
    ctx.textBaseline = 'middle'; ctx.fillText('ILLUMINATING', 64, 75);
  });

  // black-powder fuse: a tight twist of cord
  painter('jl25_fuse', function (ctx) {
    for (var y = -CELL; y < CELL * 2; y += 10) {
      ctx.strokeStyle = (y / 10) % 2 ? 'rgba(255,230,190,0.25)' : 'rgba(0,0,0,0.35)';
      ctx.lineWidth = 5;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(CELL, y + 40); ctx.stroke();
    }
  });

  // @@ jl25 painters go above this line @@

  // -- 2026, America 250: the bell, the cake, the parade and the pen

  // a birthday candle's twist
  painter('jl26_candle', function (ctx) {
    for (var y = -CELL; y < CELL * 2; y += 24) {
      ctx.fillStyle = 'rgba(255,255,255,0.75)';
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(CELL, y + 60); ctx.lineTo(CELL, y + 72); ctx.lineTo(0, y + 12);
      ctx.closePath(); ctx.fill();
    }
  });

  // 250, in brass numerals on a dark plate
  painter('jl26_250', function (ctx) {
    ctx.fillStyle = '#2a1e16'; ctx.fillRect(0, 24, CELL, 80);
    ctx.strokeStyle = '#e8b830'; ctx.lineWidth = 3; ctx.strokeRect(4, 28, 120, 72);
    ctx.fillStyle = '#f2c84a'; ctx.font = 'bold 58px Georgia, serif'; ctx.textAlign = 'center';
    ctx.textBaseline = 'middle'; ctx.fillText('250', 64, 66);
    jlStar(ctx, 14, 64, 6, '#f2c84a'); jlStar(ctx, 114, 64, 6, '#f2c84a');
  });

  painter('stencil_jl26', stencil({ top: 'AMERICA', bottom: '250  1776-2026', icon: 'libertybell',
                                    ink: 'rgba(255,211,106,0.95)', glow: '#ffd36a',
                                    font: 'Georgia, serif', frame: 'round' }));

  // the bell: a lettered band round its shoulder, a patina, and the crack
  painter('jl26_bell', function (ctx) {
    var rnd = scatter(733);
    for (var i = 0; i < 60; i++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(120,150,110,0.14)' : 'rgba(30,20,10,0.14)';
      ctx.beginPath(); ctx.ellipse(rnd() * CELL, rnd() * CELL, 3 + rnd() * 8, 2 + rnd() * 5, rnd() * 3, 0,
                                   Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = 'rgba(255,230,180,0.18)'; ctx.fillRect(0, 22, CELL, 2); ctx.fillRect(0, 40, CELL, 2);
    ctx.fillStyle = 'rgba(30,20,10,0.75)'; ctx.font = 'bold 9px Georgia, serif'; ctx.textAlign = 'left';
    ctx.textBaseline = 'middle'; ctx.fillText('PROCLAIM LIBERTY THROUGHOUT', 2, 31);
    ctx.fillStyle = 'rgba(255,230,180,0.18)'; ctx.fillRect(0, 108, CELL, 3);
    // the crack: a jagged dark line up from the lip
    ctx.strokeStyle = 'rgba(10,6,4,0.9)'; ctx.lineWidth = 3; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(60, 128); ctx.lineTo(63, 116); ctx.lineTo(58, 106); ctx.lineTo(62, 96);
    ctx.lineTo(57, 84); ctx.lineTo(61, 72); ctx.lineTo(58, 62); ctx.lineTo(60, 52); ctx.stroke();
    ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(58, 106); ctx.lineTo(52, 100); ctx.stroke();
  });

  // the old circle flag: thirteen stars in a ring on blue, thirteen stripes
  painter('jl26_betsy', function (ctx) {
    for (var k = 0; k < 13; k++) {
      ctx.fillStyle = k % 2 ? '#f4f6f8' : '#c8202f';
      ctx.fillRect(0, k * CELL / 13, CELL, CELL / 13 + 0.5);
    }
    ctx.fillStyle = '#22306e'; ctx.fillRect(0, 0, 60, 69);
    for (var s = 0; s < 13; s++) {
      var a = s * Math.PI * 2 / 13 - Math.PI / 2;
      jlStar(ctx, 30 + Math.cos(a) * 21, 34.5 + Math.sin(a) * 21, 3.2, '#ffffff');
    }
  });

  // frosting: piped swags in red and blue, rosettes between
  painter('jl26_frosting', function (ctx) {
    ctx.fillStyle = 'rgba(255,255,255,0.4)'; ctx.fillRect(0, 0, CELL, 8);
    for (var x = 0; x < CELL; x += 32) {
      ctx.strokeStyle = '#c8202f'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(x + 16, 30, 16, 0.1, Math.PI - 0.1); ctx.stroke();
      ctx.strokeStyle = '#2a5ad8'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.arc(x + 16, 46, 14, 0.15, Math.PI - 0.15); ctx.stroke();
      ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(x, 34, 6, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(0,0,0,0.12)'; ctx.beginPath(); ctx.arc(x + 1, 35, 3, 0, Math.PI * 2); ctx.fill();
    }
    for (var k = 0; k < 4; k++) {
      ctx.fillStyle = 'rgba(200,190,170,0.25)'; ctx.fillRect(0, 70 + k * 14, CELL, 2);
    }
  });

  // white clapboard: lapped boards, a shadow under each
  painter('jl26_clapboard', function (ctx) {
    for (var y = 0; y < CELL; y += 16) {
      ctx.fillStyle = 'rgba(0,0,0,0.16)'; ctx.fillRect(0, y + 13, CELL, 3);
      ctx.fillStyle = 'rgba(255,255,255,0.4)'; ctx.fillRect(0, y, CELL, 2);
    }
  });

  // the mitre cap's front: thirteen embroidered stars round XIII
  painter('jl26_mitre', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.08)'; for (var k = 0; k < CELL; k += 3) ctx.fillRect(0, k, CELL, 1);
    for (var s = 0; s < 13; s++) {
      var a = s * Math.PI * 2 / 13 - Math.PI / 2;
      jlStar(ctx, 64 + Math.cos(a) * 34, 60 + Math.sin(a) * 34, 5, '#f4f6f8');
    }
    ctx.fillStyle = '#f2c84a'; ctx.font = 'bold 24px Georgia, serif'; ctx.textAlign = 'center';
    ctx.textBaseline = 'middle'; ctx.fillText('XIII', 64, 62);
    ctx.strokeStyle = '#f2c84a'; ctx.lineWidth = 3; ctx.strokeRect(14, 104, 100, 14);
  });

  // a woven ring of thirteen stars, over and over: the sash, the cap band
  painter('jl26_stars13', function (ctx) {
    for (var x = 32; x < CELL; x += 64) {
      for (var s = 0; s < 13; s++) {
        var a = s * Math.PI * 2 / 13 - Math.PI / 2;
        jlStar(ctx, x + Math.cos(a) * 22, 64 + Math.sin(a) * 22, 3.4, '#f4f6f8');
      }
    }
  });

  // the Declaration: a heading, lines of copperplate, and a crowd of big
  // signatures at the bottom
  painter('jl26_declaration', function (ctx) {
    ctx.fillStyle = 'rgba(160,120,60,0.18)'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = '#2a1e16'; ctx.font = 'italic bold 11px Georgia, serif'; ctx.textAlign = 'center';
    ctx.fillText('In Party, July 4, 2026.', 64, 12);
    ctx.font = 'bold 9px Georgia, serif';
    ctx.fillText('The unanimous Declaration', 64, 24);
    ctx.fillText('of the Guests of Blockhaven', 64, 34);
    var rnd = scatter(739);
    ctx.strokeStyle = 'rgba(42,30,22,0.55)'; ctx.lineWidth = 1;
    for (var y = 44; y < 84; y += 4) {
      ctx.beginPath(); ctx.moveTo(10, y);
      for (var x = 10; x < 118; x += 4) ctx.lineTo(x, y + (rnd() - 0.5) * 1.6);
      ctx.stroke();
    }
    ctx.lineWidth = 1.6; ctx.strokeStyle = 'rgba(30,24,60,0.8)';
    for (var n = 0; n < 9; n++) {
      var sx = 10 + (n % 3) * 38 + rnd() * 6, sy = 92 + Math.floor(n / 3) * 12;
      ctx.beginPath(); ctx.moveTo(sx, sy);
      for (var t = 0; t < 8; t++) ctx.quadraticCurveTo(sx + t * 4 + 2, sy - 6 + rnd() * 10, sx + t * 4 + 4, sy);
      ctx.stroke();
    }
  });

  // the parade drum's shell: an eagle under thirteen stars
  painter('jl26_drum', function (ctx) {
    ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.fillRect(0, 0, CELL, 20);
    for (var s = 0; s < 13; s++) {
      jlStar(ctx, 6 + s * 9.5, 20, 3.4, '#f4f6f8');
    }
    ctx.fillStyle = '#f2c84a';
    ctx.beginPath(); ctx.moveTo(64, 46); ctx.quadraticCurveTo(30, 40, 16, 66); ctx.quadraticCurveTo(40, 60, 54, 70);
    ctx.lineTo(64, 96); ctx.lineTo(74, 70); ctx.quadraticCurveTo(88, 60, 112, 66); ctx.quadraticCurveTo(98, 40, 64, 46);
    ctx.fill();
    ctx.fillStyle = '#f4f6f8'; ctx.beginPath(); ctx.arc(64, 48, 7, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#c8202f'; ctx.fillRect(58, 72, 12, 14);
  });

  // the Continental coat's front: buff facings and waistcoat, gold buttons,
  // lace at the throat
  painter('jl26_continental', function (ctx) {
    ctx.fillStyle = '#d8c8a0'; ctx.fillRect(40, 0, 48, CELL);
    ctx.fillStyle = '#e4d6b0'; ctx.fillRect(28, 0, 12, CELL); ctx.fillRect(88, 0, 12, CELL);
    ctx.fillStyle = '#e8b830';
    for (var y = 24; y < CELL; y += 14) {
      ctx.beginPath(); ctx.arc(64, y, 2.8, 0, Math.PI * 2); ctx.fill();
      ctx.beginPath(); ctx.arc(34, y + 6, 2.6, 0, Math.PI * 2); ctx.arc(94, y + 6, 2.6, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = '#ffffff';
    for (var k = 0; k < 4; k++) {
      ctx.beginPath(); ctx.ellipse(64, 6 + k * 6, 12 - k * 2, 5, 0, 0, Math.PI * 2); ctx.fill();
    }
    ctx.strokeStyle = 'rgba(0,0,0,0.15)'; ctx.lineWidth = 1;
    for (k = 0; k < 4; k++) { ctx.beginPath(); ctx.ellipse(64, 6 + k * 6, 12 - k * 2, 5, 0, 0, Math.PI); ctx.stroke(); }
  });

  // buff breeches above, white stockings below, a buckle at the knee
  painter('jl26_breeches', function (ctx) {
    ctx.fillStyle = '#f4f2ea'; ctx.fillRect(0, 70, CELL, 58);
    ctx.fillStyle = 'rgba(0,0,0,0.12)'; for (var y = 74; y < CELL; y += 4) ctx.fillRect(0, y, CELL, 1);
    ctx.fillStyle = '#c8b888'; ctx.fillRect(0, 62, CELL, 8);
    ctx.fillStyle = '#e8b830'; ctx.fillRect(56, 60, 16, 12);
    ctx.fillStyle = '#c8b888'; ctx.fillRect(60, 63, 8, 6);
  });

  // @@ jl26 painters go above this line @@

  // @@ july4 painters go above this line @@

  /* ----------------------------------------------------------- Christmas
     The decals of the Christmas crates, 2022 to 2026. */
  /* -- 2022 Frostfall: snow, knitwear and a lacquered snow globe */

  // packed snow: soft blue-grey hollows and glints over white
  painter('xm_snow', function (ctx) {
    var rnd = scatter(211);
    for (var k = 0; k < 34; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 6 + rnd() * 14;
      around(ctx, x, y, function (g) {
        var grad = g.createRadialGradient(0, 0, 1, 0, 0, r);
        grad.addColorStop(0, 'rgba(150,180,215,0.20)'); grad.addColorStop(1, 'rgba(150,180,215,0)');
        g.fillStyle = grad; g.beginPath(); g.arc(0, 0, r, 0, Math.PI * 2); g.fill();
      });
    }
    for (k = 0; k < 70; k++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(255,255,255,0.9)' : 'rgba(190,225,255,0.7)';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 1.6, 1.6);
    }
  });

  // gilt scrollwork for a lacquered music box: gold curls and dots in a band
  painter('xm_giltscroll', function (ctx) {
    ctx.strokeStyle = 'rgba(242,194,48,0.95)'; ctx.lineWidth = 2.4; ctx.lineCap = 'round';
    ctx.fillStyle = 'rgba(255,226,120,0.95)';
    ctx.fillRect(0, 10, CELL, 3); ctx.fillRect(0, 115, CELL, 3);
    for (var col = 0; col < 4; col++) {
      var x = col * 32 + 16;
      around(ctx, x, 64, function (g) {
        g.beginPath(); g.arc(-7, -10, 9, Math.PI * 0.2, Math.PI * 1.6); g.stroke();
        g.beginPath(); g.arc(7, 10, 9, Math.PI * 1.2, Math.PI * 2.6); g.stroke();
        g.beginPath(); g.moveTo(-14, 24); g.quadraticCurveTo(0, 0, 14, -24); g.stroke();
        g.beginPath(); g.arc(0, 0, 3, 0, Math.PI * 2); g.fill();
        g.beginPath(); g.arc(0, -38, 2.4, 0, Math.PI * 2); g.fill();
        g.beginPath(); g.arc(0, 38, 2.4, 0, Math.PI * 2); g.fill();
      });
    }
  });

  /* Knitting: one stitch is a little V of two loops; a pattern is a grid of
     them.  ``grid`` rows are strings, one character a stitch, looked up in
     ``colours`` ('.' is the garment's own colour, drawn as shading only). */
  function xmStitch(ctx, x, y, size, colour) {
    var w = size / 2;
    ctx.fillStyle = colour;
    ctx.save(); ctx.translate(x + w * 0.55, y + size / 2); ctx.rotate(-0.42);
    ctx.beginPath(); ctx.ellipse(0, 0, w * 0.48, size * 0.46, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
    ctx.save(); ctx.translate(x + w * 1.45, y + size / 2); ctx.rotate(0.42);
    ctx.beginPath(); ctx.ellipse(0, 0, w * 0.48, size * 0.46, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
  function xmKnit(ctx, grid, colours, size, ox, oy) {
    size = size || 8; ox = ox || 0; oy = oy || 0;
    for (var r = 0; r < grid.length; r++) {
      for (var c = 0; c < grid[r].length; c++) {
        var ch = grid[r][c];
        var colour = colours[ch] || (r % 2 ? 'rgba(0,0,0,0.16)' : 'rgba(255,255,255,0.10)');
        xmStitch(ctx, ox + c * size, oy + r * size, size, colour);
      }
    }
  }
  var XM_FLAKE7 = ['W..W..W', '.W.W.W.', '..WWW..', 'WWW.WWW', '..WWW..', '.W.W.W.', 'W..W..W'];

  // a Fair Isle sweater: a red band, a row of snowflakes, a zigzag, plain knit
  painter('xm_fairisle', function (ctx) {
    var rows = ['RRRRRRRRRRRRRRRR', 'W.W.W.W.W.W.W.W.'];
    for (var r = 0; r < 7; r++) rows.push('.' + XM_FLAKE7[r] + '.' + XM_FLAKE7[r]);
    rows.push('.W.W.W.W.W.W.W.W');
    rows.push('R...R...R...R...');
    rows.push('.R.R.R.R.R.R.R.R');
    rows.push('..R...R...R...R.');
    rows.push('................');
    rows.push('................');
    rows.push('................');
    xmKnit(ctx, rows, { R: '#c4283a', W: '#f4ecdc' }, 8);
  });

  // the sweater's chest: a yoke of zigzags and stars, and a big snowflake
  painter('xm_tee_yoke', function (ctx) {
    var rows = [];
    for (var r = 0; r < 16; r++) {
      var line = '';
      for (var c = 0; c < 16; c++) {
        var ch = '.';
        if (r === 0) ch = 'R';
        else if (r === 1) ch = c % 2 ? '.' : 'W';
        else if (r === 2) ch = (c + 1) % 4 === 0 ? 'R' : '.';
        else {
          var dx = Math.abs(c - 7.5), dy = Math.abs(r - 9.5);
          var cx = c - 7.5, cy = r - 9.5;
          var arm = (dx < 1 && dy < 5.6) || (dy < 1 && dx < 5.6) ||
                    (Math.abs(Math.abs(cx) - Math.abs(cy)) < 0.8 && dx < 4.2 && dy < 4.2);
          if (arm && !(dx < 1 && dy < 1)) ch = 'W';
          else if (dx < 1 && dy < 1) ch = 'R';
        }
        line += ch;
      }
      rows.push(line);
    }
    xmKnit(ctx, rows, { R: '#c4283a', W: '#f4ecdc' }, 8);
  });

  // a puffer's quilting: padded bands, each lit on top and shaded beneath
  painter('xm_quilt', function (ctx) {
    for (var y = 0; y < CELL; y += 16) {
      var g = ctx.createLinearGradient(0, y, 0, y + 16);
      g.addColorStop(0, 'rgba(255,255,255,0.22)'); g.addColorStop(0.45, 'rgba(255,255,255,0.04)');
      g.addColorStop(1, 'rgba(0,0,0,0.26)');
      ctx.fillStyle = g; ctx.fillRect(0, y, CELL, 16);
      ctx.fillStyle = 'rgba(10,20,40,0.45)';
      for (var x = 0; x < CELL; x += 6) ctx.fillRect(x, y + 15, 3, 1.4);
    }
  });

  // an umbrella's panels: red and cream, a snowflake on every cream one
  painter('xm_umbrella', function (ctx) {
    for (var k = 0; k < 8; k++) {
      ctx.fillStyle = k % 2 ? '#f4ecdc' : '#c4281c';
      ctx.fillRect(k * 16, 0, 16, CELL);
      if (k % 2) {
        ctx.strokeStyle = '#3a6fb0'; ctx.lineWidth = 1.6; ctx.lineCap = 'round';
        for (var a = 0; a < 3; a++) {
          var ang = a * Math.PI / 3;
          ctx.beginPath();
          ctx.moveTo(k * 16 + 8 - Math.cos(ang) * 5, 64 - Math.sin(ang) * 5);
          ctx.lineTo(k * 16 + 8 + Math.cos(ang) * 5, 64 + Math.sin(ang) * 5);
          ctx.stroke();
        }
      }
    }
    ctx.fillStyle = 'rgba(0,0,0,0.18)';
    for (k = 0; k < 8; k++) ctx.fillRect(k * 16, 0, 1, CELL);
  });

  // a cocoa mug's print: a red band of snowflakes between green rules
  painter('xm_mug', function (ctx) {
    ctx.fillStyle = '#c4281c'; ctx.fillRect(0, 40, CELL, 48);
    ctx.fillStyle = '#2a8a4a'; ctx.fillRect(0, 34, CELL, 4); ctx.fillRect(0, 90, CELL, 4);
    ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 2.2; ctx.lineCap = 'round';
    for (var k = 0; k < 4; k++) {
      var x = k * 32 + 16;
      for (var a = 0; a < 3; a++) {
        var ang = a * Math.PI / 3;
        ctx.beginPath();
        ctx.moveTo(x - Math.cos(ang) * 11, 64 - Math.sin(ang) * 11);
        ctx.lineTo(x + Math.cos(ang) * 11, 64 + Math.sin(ang) * 11);
        ctx.stroke();
      }
    }
  });

  // woven wicker: over-and-under strands in honey and brown
  painter('xm_wicker', function (ctx) {
    ctx.fillStyle = 'rgba(60,34,14,0.55)'; ctx.fillRect(0, 0, CELL, CELL);
    for (var row = 0; row < 8; row++) {
      for (var col = 0; col < 8; col++) {
        var x = col * 16, y = row * 16, across = (row + col) % 2 === 0;
        var g = across ? ctx.createLinearGradient(0, y, 0, y + 16) : ctx.createLinearGradient(x, 0, x + 16, 0);
        g.addColorStop(0, 'rgba(120,80,40,0.9)'); g.addColorStop(0.5, 'rgba(232,190,120,0.95)');
        g.addColorStop(1, 'rgba(120,80,40,0.9)');
        ctx.fillStyle = g;
        ctx.beginPath();
        if (ctx.roundRect) ctx.roundRect(x + 1, y + 1, 14, 14, 4); else ctx.rect(x + 1, y + 1, 14, 14);
        ctx.fill();
      }
    }
  });

  painter('stencil_xm22', stencil({ top: 'FROSTFALL', bottom: 'FIRST SNOW 2022', icon: 'snowflake',
                                    ink: 'rgba(16,30,62,0.9)',
                                    frame: 'round', size2: 13 }));
  /* -- 2023 Gingerbread Junction: cookies, icing, sugar and peppermint */

  // baked gingerbread: a warm crust, darker freckles, a few cracks in it
  painter('xm_gingerbread', function (ctx) {
    var rnd = scatter(223);
    for (var k = 0; k < 90; k++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(90,40,10,0.30)' : 'rgba(255,214,160,0.18)';
      var x = rnd() * CELL, y = rnd() * CELL, r = 1 + rnd() * 2.6;
      ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    }
    ctx.strokeStyle = 'rgba(80,36,8,0.35)'; ctx.lineWidth = 1;
    for (k = 0; k < 6; k++) {
      var cx = rnd() * CELL, cy = rnd() * CELL;
      ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + rnd() * 16 - 8, cy + rnd() * 10 - 5);
      ctx.lineTo(cx + rnd() * 20 - 10, cy + rnd() * 16 - 8); ctx.stroke();
    }
  });

  /* A gingerbread man's icing, laid out over the gingerman mesh's outline
     (x -0.4..0.4, y -0.5..0.5): eyes and a smile, buttons, zigzag cuffs. */
  painter('xm_gingerface', function (ctx) {
    function px(x) { return (x + 0.4) / 0.8 * CELL; }
    function py(y) { return (0.5 - y) * CELL; }
    var rnd = scatter(227);
    for (var k = 0; k < 40; k++) {
      ctx.fillStyle = 'rgba(90,40,10,0.28)';
      ctx.beginPath(); ctx.arc(rnd() * CELL, rnd() * CELL, 1 + rnd() * 1.6, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = '#fdf6ec'; ctx.strokeStyle = '#fdf6ec'; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.arc(px(-0.045), py(0.40), 3.4, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(px(0.045), py(0.40), 3.4, 0, Math.PI * 2); ctx.fill();
    ctx.lineWidth = 2.6;
    ctx.beginPath(); ctx.arc(px(0), py(0.37), 7, 0.15 * Math.PI, 0.85 * Math.PI); ctx.stroke();
    function zig(x0, y0, x1, y1, n) {
      ctx.beginPath();
      for (var i = 0; i <= n; i++) {
        var t = i / n, off = (i % 2 ? 3.5 : -3.5);
        var x = x0 + (x1 - x0) * t, y = y0 + (y1 - y0) * t;
        var nx = -(y1 - y0), ny = (x1 - x0), l = Math.hypot(nx, ny) || 1;
        ctx[i ? 'lineTo' : 'moveTo'](x + nx / l * off, y + ny / l * off);
      }
      ctx.stroke();
    }
    ctx.lineWidth = 2.4;
    zig(px(0.29), py(0.24), px(0.33), py(0.06), 5);
    zig(px(-0.29), py(0.24), px(-0.33), py(0.06), 5);
    zig(px(0.15), py(-0.40), px(0.29), py(-0.36), 5);
    zig(px(-0.15), py(-0.40), px(-0.29), py(-0.36), 5);
    [['#e8344a', 0.14], ['#2fbf5f', 0.03], ['#f2c230', -0.08]].forEach(function (b) {
      ctx.fillStyle = b[0];
      ctx.beginPath(); ctx.arc(px(0), py(b[1]), 5, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.6)';
      ctx.beginPath(); ctx.arc(px(0) - 1.6, py(b[1]) - 1.6, 1.6, 0, Math.PI * 2); ctx.fill();
    });
  });

  // a coat of sugar: crystals catching the light
  painter('xm_sugar', function (ctx) {
    var rnd = scatter(229);
    for (var k = 0; k < 220; k++) {
      ctx.fillStyle = rnd() > 0.3 ? 'rgba(255,255,255,0.55)' : 'rgba(255,255,255,0.95)';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 1.5 + rnd() * 1.5, 1.5 + rnd() * 1.5);
    }
  });

  // a peppermint's face: six red swirls on white, round the middle
  painter('xm_swirl', function (ctx) {
    ctx.fillStyle = '#fbf8f4';
    ctx.beginPath(); ctx.arc(64, 64, 64, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#d62828';
    for (var k = 0; k < 6; k++) {
      var a0 = k * Math.PI / 3;
      ctx.beginPath();
      ctx.moveTo(64, 64);
      for (var t = 0; t <= 1.0001; t += 0.05) {
        var a = a0 + t * 1.1, r = 6 + t * 58;
        ctx.lineTo(64 + Math.cos(a) * r, 64 + Math.sin(a) * r);
      }
      for (t = 1; t >= -0.0001; t -= 0.05) {
        var b = a0 + 0.42 + t * 1.1, rr = 6 + t * 58;
        ctx.lineTo(64 + Math.cos(b) * rr, 64 + Math.sin(b) * rr);
      }
      ctx.closePath(); ctx.fill();
    }
    ctx.fillStyle = 'rgba(255,255,255,0.35)';
    ctx.beginPath(); ctx.ellipse(46, 40, 18, 9, -0.6, 0, Math.PI * 2); ctx.fill();
  });

  // piped icing: a zigzag bead between two lines, on nothing
  painter('xm_icingzag', function (ctx) {
    ctx.strokeStyle = '#fdf6ec'; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.lineWidth = 5;
    ctx.beginPath();
    for (var x = -8; x <= CELL + 8; x += 8) ctx.lineTo(x, (x / 8) % 2 ? 46 : 82);
    ctx.stroke();
    ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(0, 28); ctx.lineTo(CELL, 28); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, 100); ctx.lineTo(CELL, 100); ctx.stroke();
    ctx.fillStyle = '#fdf6ec';
    for (x = 8; x < CELL; x += 16) { ctx.beginPath(); ctx.arc(x, 14, 3, 0, Math.PI * 2); ctx.fill(); }
  });

  // gingham: red over cream, the tablecloth under every cookie jar
  painter('xm_gingham', function (ctx) {
    ctx.fillStyle = '#fbf3e6'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(196,40,28,0.55)';
    for (var k = 0; k < CELL; k += 16) { ctx.fillRect(k, 0, 8, CELL); ctx.fillRect(0, k, CELL, 8); }
  });

  // an ugly sweater all over: zigzags, gingerbread men and candy canes
  painter('xm_uglyknit', function (ctx) {
    var G = ['..BB....', '.BBBB...', '..BB....', 'BBBBBB..', '.BBBB...', '.B..B...', 'B....B..', '........'];
    var rows = ['W.W.W.W.W.W.W.W.', '.G.G.G.G.G.G.G.G', 'G...G...G...G...', '................'];
    for (var r = 0; r < 8; r++) rows.push(G[r].replace(/B/g, 'B') + G[(r + 4) % 8].replace(/B/g, 'C'));
    rows.push('................');
    rows.push('G...G...G...G...');
    rows.push('.G.G.G.G.G.G.G.G');
    rows.push('W.W.W.W.W.W.W.W.');
    xmKnit(ctx, rows, { W: '#f4ecdc', G: '#1e7a36', B: '#c98a42', C: '#f4ecdc' }, 8);
  });

  // the sweater's chest: one enormous knitted gingerbread man
  painter('xm_tee_ugly', function (ctx) {
    var man = ['......BBBB......', '.....BBBBBB.....', '.....BWBBWB.....', '.....BBBBBB.....',
               '......BRRB......', '.BBBBBBBBBBBBBB.', 'BBBBBBBYBBBBBBBB', '.BB...BBBB...BB.',
               '......BBBB......', '......BGBB......', '.....BBBBBB.....', '.....BBBBBB.....',
               '....BBB..BBB....', '...BBB....BBB...', '..WBB......BBW..', '..WW........WW..'];
    xmKnit(ctx, man, { B: '#c98a42', W: '#f4ecdc', R: '#f4ecdc', Y: '#f2c230', G: '#1e7a36' }, 8);
  });

  // candy stripes round and round
  painter('xm_candystripe', function (ctx) {
    for (var y = 0; y < CELL; y += 32) {
      ctx.fillStyle = '#d62828'; ctx.fillRect(0, y, CELL, 14);
      ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(0, y + 2, CELL, 3);
    }
  });

  // licorice: a twist of glossy ridges
  painter('xm_licorice', function (ctx) {
    ctx.save();
    ctx.translate(64, 64); ctx.rotate(-0.7); ctx.translate(-64, -64);
    for (var x = -CELL; x < CELL * 2; x += 14) {
      var g = ctx.createLinearGradient(x, 0, x + 14, 0);
      g.addColorStop(0, 'rgba(0,0,0,0.35)'); g.addColorStop(0.5, 'rgba(255,255,255,0.35)');
      g.addColorStop(1, 'rgba(0,0,0,0.35)');
      ctx.fillStyle = g; ctx.fillRect(x, -CELL, 14, CELL * 3);
    }
    ctx.restore();
  });

  // fruitcake: a dark crumb studded with cherries, peel and nuts
  painter('xm_fruitcake', function (ctx) {
    var rnd = scatter(233);
    var bits = ['#c4182a', '#2f9f3f', '#f2a630', '#e8d2a0', '#5a1a10'];
    for (var k = 0; k < 70; k++) {
      ctx.fillStyle = bits[k % bits.length];
      var x = rnd() * CELL, y = rnd() * CELL;
      ctx.save(); ctx.translate(x, y); ctx.rotate(rnd() * 3);
      ctx.fillRect(-2.5, -2, 5 + rnd() * 3, 4); ctx.restore();
    }
  });

  painter('stencil_xm23', stencil({ top: 'GINGERBREAD', bottom: 'JUNCTION 2023', icon: 'gingerbread',
                                    ink: 'rgba(150,24,30,0.92)', font: 'Georgia, serif',
                                    frame: 'box', size: 15, size2: 13 }));
  /* -- 2024 North Pole Express: red livery, coal, brown paper and tickets */

  // engine livery: gold lining panels round a red that has been polished every night
  painter('xm_livery', function (ctx) {
    var g = ctx.createLinearGradient(0, 0, 0, CELL);
    g.addColorStop(0, 'rgba(255,255,255,0.10)'); g.addColorStop(0.5, 'rgba(255,255,255,0)');
    g.addColorStop(1, 'rgba(0,0,0,0.18)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#e8b84a'; ctx.lineWidth = 3;
    var panel = function (x, y, w, h, r) {
      ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r);
      ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r);
      ctx.closePath(); ctx.stroke();
    };
    panel(10, 12, 108, 104, 12);
    ctx.lineWidth = 1;
    panel(16, 18, 96, 92, 8);
    ctx.fillStyle = '#e8b84a';
    [[16, 18], [112, 18], [16, 110], [112, 110]].forEach(function (q) {
      ctx.beginPath(); ctx.arc(q[0], q[1], 3, 0, Math.PI * 2); ctx.fill();
    });
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 24px Georgia, serif';
    ctx.fillStyle = 'rgba(60,8,12,0.6)'; ctx.fillText('N.P.R.', 65, 65);
    ctx.fillStyle = '#f2cf6a'; ctx.fillText('N.P.R.', 64, 64);
  });

  // a heap of coal: faceted black lumps with a cold glint on the edges
  painter('xm_coal', function (ctx) {
    var rnd = scatter(241);
    ctx.fillStyle = '#16161a'; ctx.fillRect(0, 0, CELL, CELL);
    for (var k = 0; k < 60; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 6 + rnd() * 9, n = 5 + Math.floor(rnd() * 3);
      var shade = 20 + Math.floor(rnd() * 26);
      ctx.fillStyle = 'rgb(' + shade + ',' + shade + ',' + (shade + 6) + ')';
      ctx.beginPath();
      for (var i = 0; i < n; i++) {
        var a = i / n * Math.PI * 2 + rnd() * 0.5, rr = r * (0.7 + rnd() * 0.4);
        ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
      }
      ctx.closePath(); ctx.fill();
      ctx.strokeStyle = 'rgba(170,180,200,' + (0.15 + rnd() * 0.3) + ')'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x - r * 0.6, y - r * 0.3); ctx.lineTo(x + r * 0.1, y - r * 0.7);
      ctx.stroke();
    }
  });

  // a driving wheel: rim, twelve spokes, the hub and its crescent counterweight
  painter('xm_wheel', function (ctx) {
    ctx.fillStyle = '#a8141e';
    ctx.beginPath(); ctx.arc(64, 64, 62, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#1c1c22';
    ctx.beginPath(); ctx.arc(64, 64, 52, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#a8141e'; ctx.lineWidth = 6; ctx.lineCap = 'round';
    for (var k = 0; k < 12; k++) {
      var a = k * Math.PI / 6;
      ctx.beginPath(); ctx.moveTo(64 + Math.cos(a) * 14, 64 + Math.sin(a) * 14);
      ctx.lineTo(64 + Math.cos(a) * 52, 64 + Math.sin(a) * 52); ctx.stroke();
    }
    ctx.fillStyle = '#a8141e';
    ctx.beginPath(); ctx.arc(64, 64, 52, 0.5 * Math.PI + 0.7, 0.5 * Math.PI + 2.4);
    ctx.arc(64, 64, 34, 0.5 * Math.PI + 2.4, 0.5 * Math.PI + 0.7, true); ctx.fill();
    ctx.fillStyle = '#e8b84a';
    ctx.beginPath(); ctx.arc(64, 64, 15, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#7a5a1a';
    ctx.beginPath(); ctx.arc(64, 64, 5, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#e8b84a'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(64, 64, 58, 0, Math.PI * 2); ctx.stroke();
    ctx.strokeStyle = 'rgba(0,0,0,0.6)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(64, 64, 63, 0, Math.PI * 2); ctx.stroke();
  });

  // brown paper: fibres, a crease or two and the scuffs of the journey
  painter('xm_brownpaper', function (ctx) {
    var rnd = scatter(251);
    for (var k = 0; k < 160; k++) {
      ctx.strokeStyle = rnd() > 0.5 ? 'rgba(90,60,24,0.18)' : 'rgba(255,240,210,0.16)';
      ctx.lineWidth = 1;
      var x = rnd() * CELL, y = rnd() * CELL, a = rnd() * Math.PI, l = 3 + rnd() * 9;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
      ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(80,50,20,0.22)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(0, 40); ctx.lineTo(CELL, 52); ctx.stroke();
    ctx.strokeStyle = 'rgba(255,240,210,0.25)'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(0, 42); ctx.lineTo(CELL, 54); ctx.stroke();
    ctx.strokeStyle = 'rgba(80,50,20,0.16)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(86, 0); ctx.lineTo(76, CELL); ctx.stroke();
  });

  // a parcel label: the address in crayon, a stamp and the North Pole postmark
  painter('xm_label', function (ctx) {
    ctx.fillStyle = '#fbf6e8'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#a8141e'; ctx.lineWidth = 5; ctx.strokeRect(5, 5, 118, 118);
    ctx.fillStyle = '#a8141e'; ctx.fillRect(80, 14, 34, 40);
    ctx.fillStyle = '#fbf6e8'; ctx.fillRect(84, 18, 26, 32);
    ctx.fillStyle = '#1e7a36';
    ctx.beginPath(); ctx.moveTo(97, 22); ctx.lineTo(106, 44); ctx.lineTo(88, 44); ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = 'rgba(31,42,74,0.7)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(80, 50, 16, 0, Math.PI * 2); ctx.stroke();
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#1f2a4a';
    ctx.font = 'bold 14px Georgia, serif'; ctx.fillText('TO:', 14, 26);
    ctx.font = 'italic bold 15px "Comic Sans MS", cursive';
    ctx.fillStyle = '#c4182a'; ctx.fillText('Blockhaven', 14, 76);
    ctx.fillStyle = '#1f2a4a'; ctx.font = 'bold 12px Georgia, serif';
    ctx.fillText('FROM: N. POLE', 14, 104);
  });

  // the conductor's cap badge: CONDUCTOR pressed into the brass
  painter('xm_badge', function (ctx) {
    ctx.strokeStyle = 'rgba(90,60,10,0.8)'; ctx.lineWidth = 4; ctx.strokeRect(6, 18, 116, 92);
    ctx.strokeStyle = 'rgba(255,240,180,0.7)'; ctx.lineWidth = 1.5; ctx.strokeRect(12, 24, 104, 80);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 18px Georgia, serif';
    ctx.fillStyle = 'rgba(255,240,180,0.7)'; ctx.fillText('CONDUCTOR', 65, 49);
    ctx.fillStyle = 'rgba(80,50,6,0.95)'; ctx.fillText('CONDUCTOR', 64, 48);
    ctx.font = 'bold 13px Georgia, serif'; ctx.fillText('N.P.R.  2024', 64, 80);
  });

  // hickory stripe: navy and white pinstripes, the cloth every driver wears
  painter('xm_hickory', function (ctx) {
    ctx.fillStyle = 'rgba(244,240,232,0.85)';
    for (var x = 0; x < CELL; x += 8) ctx.fillRect(x, 0, 2, CELL);
    ctx.fillStyle = 'rgba(0,0,0,0.12)';
    for (var y = 0; y < CELL; y += 2) ctx.fillRect(0, y, CELL, 1);
  });

  // a gift tag: BELIEVE in red, the string looped through a hole
  painter('xm_believe', function (ctx) {
    ctx.fillStyle = '#f4ecd8'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#1e7a36'; ctx.lineWidth = 4; ctx.strokeRect(8, 8, 112, 112);
    ctx.fillStyle = '#c9a26a';
    ctx.beginPath(); ctx.arc(20, 64, 7, 0, Math.PI * 2); ctx.fill();
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'italic bold 22px Georgia, serif'; ctx.fillStyle = '#c4182a';
    ctx.fillText('Believe', 70, 64);
  });

  // a mail sack: canvas, a stencilled N.P. MAIL and a broad stripe
  painter('xm_mailsack', function (ctx) {
    var rnd = scatter(263);
    for (var k = 0; k < CELL; k += 3) {
      ctx.fillStyle = 'rgba(90,70,40,0.10)'; ctx.fillRect(0, k, CELL, 1);
      ctx.fillRect(k, 0, 1, CELL);
    }
    ctx.fillStyle = 'rgba(168,20,30,0.75)'; ctx.fillRect(0, 92, CELL, 12);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 22px Verdana, sans-serif'; ctx.fillStyle = 'rgba(31,42,74,0.82)';
    ctx.fillText('N.P.', 64, 40); ctx.fillText('MAIL', 64, 68);
    for (k = 0; k < 30; k++) {
      ctx.fillStyle = 'rgba(232,220,190,' + (0.2 + rnd() * 0.3) + ')';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 2 + rnd() * 3, 1 + rnd() * 2);
    }
  });

  // a letter to the North Pole: the envelope, a stamp and the address in crayon
  painter('xm_letter', function (ctx) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = 'rgba(0,0,0,0.12)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(64, 60); ctx.lineTo(CELL, 0); ctx.stroke();
    ctx.fillStyle = '#c4182a'; ctx.fillRect(92, 10, 26, 30);
    ctx.fillStyle = '#ffffff'; ctx.fillRect(96, 14, 18, 22);
    ctx.fillStyle = '#c4182a';
    ctx.beginPath(); ctx.arc(105, 25, 6, 0, Math.PI * 2); ctx.fill();
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 15px "Comic Sans MS", cursive';
    ctx.fillStyle = '#2050c8'; ctx.fillText('SANTA', 60, 84);
    ctx.fillStyle = '#1e7a36'; ctx.fillText('North Pole', 60, 106);
  });

  // a conductor's coat: lapels, two rows of brass buttons and a watch pocket
  painter('xm_tee_conductor', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.28)';
    ctx.beginPath(); ctx.moveTo(20, 0); ctx.lineTo(56, 0); ctx.lineTo(64, 46); ctx.lineTo(40, 30);
    ctx.closePath(); ctx.fill();
    ctx.beginPath(); ctx.moveTo(108, 0); ctx.lineTo(72, 0); ctx.lineTo(64, 46); ctx.lineTo(88, 30);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#f4f0e6';
    ctx.beginPath(); ctx.moveTo(56, 0); ctx.lineTo(72, 0); ctx.lineTo(64, 22); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#a8141e';
    ctx.beginPath(); ctx.moveTo(59, 6); ctx.lineTo(69, 6); ctx.lineTo(64, 26); ctx.closePath(); ctx.fill();
    for (var k = 0; k < 4; k++) {
      [46, 82].forEach(function (x) {
        var y = 54 + k * 18;
        ctx.fillStyle = '#7a5a1a'; ctx.beginPath(); ctx.arc(x + 1, y + 1, 5, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = '#f2cf6a'; ctx.beginPath(); ctx.arc(x, y, 5, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = 'rgba(255,255,255,0.7)'; ctx.beginPath(); ctx.arc(x - 1.5, y - 1.5, 1.6, 0, Math.PI * 2);
        ctx.fill();
      });
    }
    ctx.strokeStyle = 'rgba(0,0,0,0.35)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(64, 46); ctx.lineTo(64, CELL); ctx.stroke();
    ctx.strokeStyle = '#e8b84a'; ctx.lineWidth = 2; ctx.strokeRect(92, 58, 20, 10);
    ctx.strokeStyle = '#f2cf6a'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(98, 60); ctx.quadraticCurveTo(84, 80, 82, 72); ctx.stroke();
    ctx.fillStyle = '#e8b84a'; ctx.fillRect(0, CELL - 6, CELL, 3);
  });

  // a ticket: ADMIT ONE, the route and a punched hole
  painter('xm_ticket', function (ctx) {
    ctx.fillStyle = '#f4e4b8'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#a8141e'; ctx.lineWidth = 4; ctx.setLineDash([6, 4]);
    ctx.strokeRect(6, 14, 116, 100); ctx.setLineDash([]);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#a8141e';
    ctx.font = 'bold 18px Georgia, serif'; ctx.fillText('ADMIT ONE', 64, 40);
    ctx.fillStyle = '#1f2a4a'; ctx.font = 'bold 12px Georgia, serif';
    ctx.fillText('NORTH POLE', 64, 66); ctx.fillText('EXPRESS', 64, 82);
    ctx.fillStyle = '#16161a';
    ctx.beginPath(); ctx.arc(102, 98, 6, 0, Math.PI * 2); ctx.fill();
  });

  painter('stencil_xm24', stencil({ top: 'NORTH POLE', bottom: 'EXPRESS  2024', icon: 'train',
                                    ink: 'rgba(242,207,106,0.95)', glow: '#e8b84a',
                                    font: 'Georgia, serif', frame: 'round', size: 16, size2: 13 }));
  /* -- 2025 Krampusnacht: shaggy fur, black willow, rust, birch and red lacquer */

  // a Krampus pelt: long matted locks, combed down, dark under light
  painter('xm_kfur', function (ctx) {
    var rnd = scatter(271);
    ctx.lineCap = 'round';
    for (var i = 0; i < 340; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, len = 10 + rnd() * 16;
      var lean = (rnd() - 0.5) * 8;
      ctx.strokeStyle = rnd() > 0.4 ? 'rgba(0,0,0,0.34)' : 'rgba(255,230,200,0.13)';
      ctx.lineWidth = 1.2 + rnd() * 2.2;
      around(ctx, x, y, function (g) {
        g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(lean * 1.5, len * 0.5, lean, len); g.stroke();
      });
    }
  });

  // black willow, woven over and under: rows of weavers bulging where they
  // pass over a stake and dipping into shadow where they go behind one
  painter('xm_kwicker', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.42)'; ctx.fillRect(0, 0, CELL, CELL);
    for (var row = 0; row < 16; row++) {
      var y = row * 8;
      for (var col = -1; col < 9; col++) {
        var x = col * 16 + (row % 2 ? 8 : 0);
        var g = ctx.createLinearGradient(0, y, 0, y + 8);
        g.addColorStop(0, 'rgba(255,226,180,0.34)'); g.addColorStop(0.45, 'rgba(255,226,180,0.12)');
        g.addColorStop(1, 'rgba(0,0,0,0.28)');
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.ellipse(x + 8, y + 4, 9.5, 3.6, 0, 0, Math.PI * 2); ctx.fill();
      }
    }
  });

  // rust: orange blooms and dark pits on old iron
  painter('xm_rust', function (ctx) {
    var rnd = scatter(277);
    for (var k = 0; k < 70; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, r = 3 + rnd() * 12;
      var g = ctx.createRadialGradient(x, y, 0, x, y, r);
      var orange = rnd() > 0.4;
      g.addColorStop(0, orange ? 'rgba(200,100,30,0.45)' : 'rgba(30,20,14,0.40)');
      g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = 'rgba(0,0,0,0.35)';
    for (k = 0; k < 40; k++) ctx.fillRect(rnd() * CELL, rnd() * CELL, 2, 2);
  });

  // a goat's horn: the growth rings, close and ridged, darkening to the tip
  painter('xm_hornridge', function (ctx) {
    var g = ctx.createLinearGradient(0, 0, 0, CELL);
    g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(40,24,12,0.55)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    for (var y = 3; y < CELL; y += 9) {
      ctx.fillStyle = 'rgba(60,40,20,0.40)'; ctx.fillRect(0, y, CELL, 3);
      ctx.fillStyle = 'rgba(255,248,230,0.22)'; ctx.fillRect(0, y + 3, CELL, 2);
    }
  });

  // a Perchten mask: carved and lacquered -- deep brows, sunken sockets,
  // furrows in the cheeks, the grain of the limewood showing through
  painter('xm_perchten', function (ctx) {
    var rnd = scatter(281);
    for (var k = 0; k < 40; k++) {
      ctx.strokeStyle = 'rgba(60,10,6,' + (0.08 + rnd() * 0.10) + ')'; ctx.lineWidth = 1;
      var y = rnd() * CELL;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.bezierCurveTo(40, y + 6, 88, y - 6, CELL, y + rnd() * 6);
      ctx.stroke();
    }
    ctx.strokeStyle = 'rgba(30,4,2,0.75)'; ctx.lineWidth = 3; ctx.lineCap = 'round';
    for (var w = 0; w < 3; w++) {
      ctx.beginPath(); ctx.moveTo(30, 10 + w * 7); ctx.quadraticCurveTo(64, 20 + w * 7, 98, 10 + w * 7);
      ctx.stroke();
    }
    ctx.fillStyle = 'rgba(20,2,0,0.85)';
    ctx.beginPath(); ctx.ellipse(40, 48, 19, 15, -0.2, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(88, 48, 19, 15, 0.2, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(30,4,2,0.7)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(22, 66); ctx.quadraticCurveTo(30, 88, 42, 98); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(106, 66); ctx.quadraticCurveTo(98, 88, 86, 98); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(14, 40); ctx.quadraticCurveTo(10, 70, 26, 112); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(114, 40); ctx.quadraticCurveTo(118, 70, 102, 112); ctx.stroke();
    ctx.fillStyle = 'rgba(255,220,200,0.18)';
    ctx.beginPath(); ctx.ellipse(30, 78, 10, 6, -0.5, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.ellipse(98, 78, 10, 6, 0.5, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = 'rgba(20,2,0,0.7)';
    ctx.beginPath(); ctx.arc(56, 76, 3, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(72, 76, 3, 0, Math.PI * 2); ctx.fill();
  });

  // a bishop's mitre: gold orphreys and a star, worked onto white silk.
  // The panels stand point-up on a turned shield, so this is drawn turned.
  painter('xm_mitre', function (ctx) {
    ctx.translate(CELL, CELL); ctx.rotate(Math.PI);
    ctx.fillStyle = '#d8a82a';
    ctx.fillRect(54, 0, 20, CELL);
    ctx.fillRect(0, 104, CELL, 18);
    ctx.fillStyle = '#f2cf6a';
    ctx.fillRect(57, 0, 2, CELL); ctx.fillRect(69, 0, 2, CELL);
    ctx.fillRect(0, 107, CELL, 2); ctx.fillRect(0, 117, CELL, 2);
    ctx.save(); ctx.translate(64, 62);
    ctx.fillStyle = '#d8a82a'; ctx.beginPath(); ctx.arc(0, 0, 22, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#f2cf6a';
    ctx.beginPath();
    for (var n = 0; n < 16; n++) {
      var a = n * Math.PI / 8, r = n % 2 ? 8 : 19;
      ctx.lineTo(Math.cos(a) * r, Math.sin(a) * r);
    }
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#b01828'; ctx.beginPath(); ctx.arc(0, 0, 6, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.6)'; ctx.beginPath(); ctx.arc(-2, -2, 2, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  });

  // gold braid worked with little red-centred quatrefoils
  painter('xm_mitre_band', function (ctx) {
    ctx.fillStyle = '#d8a82a'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.fillStyle = 'rgba(255,240,180,0.6)'; ctx.fillRect(0, 6, CELL, 3); ctx.fillRect(0, CELL - 9, CELL, 3);
    for (var x = 16; x < CELL; x += 32) {
      for (var y = 32; y < CELL; y += 64) {
        ctx.fillStyle = '#f2cf6a';
        for (var k = 0; k < 4; k++) {
          var a = k * Math.PI / 2;
          ctx.beginPath(); ctx.arc(x + Math.cos(a) * 7, y + Math.sin(a) * 7, 6, 0, Math.PI * 2); ctx.fill();
        }
        ctx.fillStyle = '#b01828'; ctx.beginPath(); ctx.arc(x, y, 4, 0, Math.PI * 2); ctx.fill();
      }
    }
  });

  // black and red, round and round, like the list it is named for
  painter('xm_naughtystripe', function (ctx) {
    for (var y = 0; y < CELL; y += 32) {
      ctx.fillStyle = '#b01828'; ctx.fillRect(0, y, CELL, 16);
      ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(0, y + 2, CELL, 2);
    }
    var rnd = scatter(283);
    for (var k = 0; k < 300; k++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.10)';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 3, 1);
    }
  });

  // a gift tag that says what everybody was thinking
  painter('xm_naughtytag', function (ctx) {
    ctx.fillStyle = '#f4ecd8'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#16171b'; ctx.lineWidth = 4; ctx.strokeRect(8, 8, 112, 112);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = 'bold 22px Georgia, serif'; ctx.fillStyle = '#b01828';
    ctx.fillText('NAUGHTY', 64, 64);
  });

  // a twisted cord: two strands spiralling round each other
  painter('xm_cord', function (ctx) {
    ctx.fillStyle = '#2a1e16'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.save(); ctx.translate(64, 64); ctx.rotate(-0.8); ctx.translate(-64, -64);
    for (var x = -CELL; x < CELL * 2; x += 12) {
      ctx.fillStyle = (x / 12) % 2 ? '#3a5240' : '#c9a26a';
      ctx.fillRect(x, -CELL, 7, CELL * 3);
      ctx.fillStyle = 'rgba(255,255,255,0.18)'; ctx.fillRect(x + 1, -CELL, 2, CELL * 3);
    }
    ctx.restore();
  });

  // the pelt's front: a red bib of fur and a chain across it with a bell
  painter('xm_tee_krampus', function (ctx) {
    ctx.fillStyle = 'rgba(138,16,24,0.85)';
    ctx.beginPath(); ctx.moveTo(34, 0); ctx.lineTo(94, 0); ctx.quadraticCurveTo(100, 70, 64, 112);
    ctx.quadraticCurveTo(28, 70, 34, 0); ctx.fill();
    var rnd = scatter(289);
    ctx.lineCap = 'round';
    for (var i = 0; i < 90; i++) {
      var x = 34 + rnd() * 60, y = rnd() * 100;
      ctx.strokeStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.25)' : 'rgba(255,200,180,0.16)';
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + (rnd() - 0.5) * 4, y + 10); ctx.stroke();
    }
    for (var k = 0; k < 11; k++) {
      var t = k / 10, cx = 8 + t * 112, cy = 14 + t * 84;
      ctx.strokeStyle = '#2a2c30'; ctx.lineWidth = 5;
      ctx.beginPath(); ctx.ellipse(cx, cy, k % 2 ? 7 : 5, k % 2 ? 4 : 6, 0.64, 0, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = '#8a8d92'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.ellipse(cx, cy, k % 2 ? 7 : 5, k % 2 ? 4 : 6, 0.64, 0, Math.PI * 2); ctx.stroke();
    }
    ctx.fillStyle = '#8a4a22';
    ctx.beginPath(); ctx.moveTo(56, 62); ctx.lineTo(72, 62); ctx.lineTo(78, 88); ctx.lineTo(50, 88);
    ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#3a3d42'; ctx.beginPath(); ctx.arc(64, 90, 4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.25)'; ctx.fillRect(58, 66, 3, 18);
  });

  // deerskin: a suede nap, saddle stitching and an edelweiss embroidered
  painter('xm_lederhosen', function (ctx) {
    var rnd = scatter(293);
    for (var i = 0; i < 500; i++) {
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.12)' : 'rgba(255,240,210,0.08)';
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 2, 2);
    }
    ctx.strokeStyle = 'rgba(240,226,190,0.75)'; ctx.lineWidth = 2; ctx.setLineDash([5, 4]);
    ctx.strokeRect(10, 10, 108, 108);
    ctx.beginPath(); ctx.moveTo(64, 10); ctx.lineTo(64, 40); ctx.stroke();
    ctx.setLineDash([]);
    ctx.save(); ctx.translate(64, 70);
    ctx.fillStyle = '#f4f2ea';
    for (var k = 0; k < 8; k++) {
      ctx.save(); ctx.rotate(k * Math.PI / 4);
      ctx.beginPath(); ctx.ellipse(0, -13, 4.5, 10, 0, 0, Math.PI * 2); ctx.fill();
      ctx.restore();
    }
    ctx.fillStyle = '#f2c230'; ctx.beginPath(); ctx.arc(0, 0, 5, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
    ctx.strokeStyle = '#2f6a3a'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(40, 100); ctx.quadraticCurveTo(52, 86, 56, 80); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(88, 100); ctx.quadraticCurveTo(76, 86, 72, 80); ctx.stroke();
  });

  // an iron chain, link through link
  painter('xm_chainlink', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(0, 0, CELL, CELL);
    for (var x = 0; x < CELL + 16; x += 32) {
      ctx.strokeStyle = '#2a2c30'; ctx.lineWidth = 9;
      ctx.beginPath(); ctx.ellipse(x, 64, 18, 26, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.strokeStyle = '#9a9da2'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.ellipse(x, 64, 18, 26, 0, 0, Math.PI * 2); ctx.stroke();
      ctx.fillStyle = '#5a5d62'; ctx.fillRect(x + 12, 58, 12, 12);
      ctx.fillStyle = '#9a9da2'; ctx.fillRect(x + 12, 60, 12, 3);
    }
  });

  // a pierced-tin lantern: stars and dots punched through, the fire behind
  painter('xm_pierced', function (ctx) {
    ctx.fillStyle = '#ffb04a'; ctx.shadowColor = '#ff7a1a'; ctx.shadowBlur = 6;
    for (var row = 0; row < 6; row++) {
      for (var col = 0; col < 6; col++) {
        var x = 10 + col * 22 + (row % 2 ? 11 : 0), y = 12 + row * 21;
        if ((row + col) % 3 === 0) {
          ctx.beginPath();
          for (var n = 0; n < 10; n++) {
            var a = n * Math.PI / 5 - Math.PI / 2, r = n % 2 ? 2.5 : 6;
            ctx.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r);
          }
          ctx.closePath(); ctx.fill();
        } else {
          ctx.beginPath(); ctx.arc(x, y, 2.2, 0, Math.PI * 2); ctx.fill();
        }
      }
    }
    ctx.shadowBlur = 0;
  });

  painter('stencil_xm25', stencil({ top: 'KRAMPUS', bottom: 'NACHT  2025', icon: 'krampus',
                                    ink: 'rgba(255,122,58,0.95)', glow: '#d8252e',
                                    font: 'Georgia, serif', frame: 'box' }));
  /* -- 2026 Aurora Winterlight: the lights, glacier ice, snow blocks and owls */

  // polar fur: thick white, the strands showing only as a soft blue-grey
  painter('xm_polarfur', function (ctx) {
    var rnd = scatter(337);
    ctx.lineCap = 'round';
    for (var i = 0; i < 280; i++) {
      var x = rnd() * CELL, y = rnd() * CELL, len = 6 + rnd() * 9, lean = (rnd() - 0.5) * 6;
      ctx.strokeStyle = rnd() > 0.5 ? 'rgba(150,170,200,0.16)' : 'rgba(255,255,255,0.35)';
      ctx.lineWidth = 1 + rnd() * 1.5;
      around(ctx, x, y, function (g) {
        g.beginPath(); g.moveTo(0, 0); g.lineTo(lean, len); g.stroke();
      });
    }
  });

  // the aurora: curtains of green rising into violet, rayed from below
  painter('xm_aurora', function (ctx) {
    var g = ctx.createLinearGradient(0, CELL, 0, 0);
    g.addColorStop(0, 'rgba(61,255,176,0.95)'); g.addColorStop(0.5, 'rgba(90,184,255,0.75)');
    g.addColorStop(1, 'rgba(164,90,255,0.85)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    var rnd = scatter(307);
    for (var k = 0; k < 40; k++) {
      var x = rnd() * CELL, w = 1 + rnd() * 4;
      ctx.fillStyle = rnd() > 0.5 ? 'rgba(255,255,255,' + (0.10 + rnd() * 0.25) + ')'
        : 'rgba(10,20,48,' + (0.10 + rnd() * 0.20) + ')';
      ctx.fillRect(x, 0, w, CELL);
    }
    ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.fillRect(0, CELL - 10, CELL, 3);
  });

  // the night with the lights in it: wavy curtains and a scatter of stars
  painter('xm_aurora_cape', function (ctx) {
    ctx.fillStyle = '#0c1430'; ctx.fillRect(0, 0, CELL, CELL);
    var rnd = scatter(311);
    [[34, '61,255,176'], [70, '164,90,255'], [96, '90,184,255']].forEach(function (band, i) {
      for (var x = 0; x < CELL; x += 2) {
        var y = band[0] + Math.sin(x / 18 + i * 2) * 10;
        var g = ctx.createLinearGradient(0, y - 30, 0, y + 6);
        g.addColorStop(0, 'rgba(' + band[1] + ',0)'); g.addColorStop(0.8, 'rgba(' + band[1] + ',0.55)');
        g.addColorStop(1, 'rgba(' + band[1] + ',0)');
        ctx.fillStyle = g; ctx.fillRect(x, y - 30, 2, 36);
      }
    });
    ctx.fillStyle = '#ffffff';
    for (var k = 0; k < 40; k++) {
      ctx.globalAlpha = 0.4 + rnd() * 0.6;
      ctx.fillRect(rnd() * CELL, rnd() * CELL, 1.5, 1.5);
    }
    ctx.globalAlpha = 1;
  });

  // hair dyed like the lights: midnight roots, green, then violet ends
  painter('xm_aurora_hair', function (ctx) {
    var g = ctx.createLinearGradient(0, 0, 0, CELL);
    // (the hair shell runs crown to hem up the texture, so the ends are at the top)
    g.addColorStop(0, '#a45aff'); g.addColorStop(0.38, '#2fd8a0'); g.addColorStop(0.62, '#1c2a5a');
    g.addColorStop(1, '#1c2a5a');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    var rnd = scatter(313);
    ctx.lineCap = 'round';
    for (var i = 0; i < 160; i++) {
      var x = rnd() * CELL;
      ctx.strokeStyle = rnd() > 0.5 ? 'rgba(0,0,0,0.20)' : 'rgba(255,255,255,0.14)';
      ctx.lineWidth = 1 + rnd();
      ctx.beginPath(); ctx.moveTo(x, rnd() * 40); ctx.lineTo(x + (rnd() - 0.5) * 6, 60 + rnd() * 68);
      ctx.stroke();
    }
  });

  // a compass rose: the four points, the north one lit, and the star over N
  painter('xm_compass', function (ctx) {
    ctx.translate(64, 64);
    ctx.strokeStyle = 'rgba(223,233,242,0.6)'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(0, 0, 54, 0, Math.PI * 2); ctx.stroke();
    for (var k = 0; k < 32; k++) {
      var a = k * Math.PI / 16;
      ctx.beginPath(); ctx.moveTo(Math.cos(a) * 50, Math.sin(a) * 50);
      ctx.lineTo(Math.cos(a) * (k % 4 ? 46 : 42), Math.sin(a) * (k % 4 ? 46 : 42)); ctx.stroke();
    }
    for (k = 0; k < 4; k++) {
      ctx.save(); ctx.rotate(k * Math.PI / 2);
      ctx.fillStyle = k === 0 ? '#3dffb0' : '#dfe9f2';
      ctx.beginPath(); ctx.moveTo(0, -40); ctx.lineTo(7, 0); ctx.lineTo(-7, 0); ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    ctx.fillStyle = '#dfe9f2'; ctx.font = 'bold 13px Georgia, serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('N', 0, -30);
    ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(0, 0, 4, 0, Math.PI * 2); ctx.fill();
  });

  // glacier ice: frost round the edges, a crack or two and trapped bubbles
  painter('xm_glacier', function (ctx) {
    var rnd = scatter(317);
    var g = ctx.createRadialGradient(64, 64, 20, 64, 64, 92);
    g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(230,248,255,0.32)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = 'rgba(255,255,255,0.7)'; ctx.lineWidth = 1.2;
    for (var k = 0; k < 6; k++) {
      var x = rnd() * CELL, y = rnd() * CELL;
      ctx.beginPath(); ctx.moveTo(x, y);
      for (var s = 0; s < 4; s++) { x += (rnd() - 0.5) * 34; y += (rnd() - 0.5) * 34; ctx.lineTo(x, y); }
      ctx.stroke();
    }
    for (k = 0; k < 24; k++) {
      ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(rnd() * CELL, rnd() * CELL, 1 + rnd() * 3, 0, Math.PI * 2); ctx.stroke();
    }
  });

  // packed snow blocks, laid in courses like an igloo's
  painter('xm_iceblocks', function (ctx) {
    ctx.strokeStyle = 'rgba(120,150,190,0.55)'; ctx.lineWidth = 2;
    for (var row = 0; row < 6; row++) {
      var y = row * 22 + 4;
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(CELL, y); ctx.stroke();
      for (var x = (row % 2 ? 16 : 0); x < CELL; x += 32) {
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + 22); ctx.stroke();
      }
    }
    ctx.fillStyle = 'rgba(255,255,255,0.4)';
    for (row = 0; row < 6; row++) ctx.fillRect(0, row * 22 + 6, CELL, 2);
  });

  // a narwhal's tusk: the left-handed spiral running up it
  painter('xm_narwhal', function (ctx) {
    ctx.save(); ctx.translate(64, 64); ctx.rotate(0.6); ctx.translate(-64, -64);
    for (var x = -CELL; x < CELL * 2; x += 14) {
      ctx.fillStyle = 'rgba(120,100,70,0.35)'; ctx.fillRect(x, -CELL, 4, CELL * 3);
      ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.fillRect(x + 5, -CELL, 3, CELL * 3);
    }
    ctx.restore();
  });

  // a snowy owl's feathers: white, flecked with dark chevrons
  painter('xm_owlspeckle', function (ctx) {
    var rnd = scatter(331);
    ctx.strokeStyle = 'rgba(40,40,46,0.75)'; ctx.lineCap = 'round';
    for (var k = 0; k < 46; k++) {
      var x = rnd() * CELL, y = rnd() * CELL, w = 3 + rnd() * 4;
      ctx.lineWidth = 1.5 + rnd() * 1.5;
      ctx.beginPath(); ctx.moveTo(x - w, y - 2); ctx.lineTo(x, y + 1); ctx.lineTo(x + w, y - 2); ctx.stroke();
    }
  });

  // a parachute canopy: orange and white gores
  painter('xm_parachute', function (ctx) {
    for (var x = 0; x < CELL; x += 32) {
      ctx.fillStyle = '#ffffff'; ctx.fillRect(x, 0, 16, CELL);
    }
    ctx.fillStyle = 'rgba(0,0,0,0.15)';
    for (x = 0; x < CELL; x += 16) ctx.fillRect(x, 0, 1, CELL);
  });

  // quilting: diamonds stitched through the padding
  painter('xm_quilted', function (ctx) {
    ctx.strokeStyle = 'rgba(0,0,0,0.35)'; ctx.lineWidth = 2; ctx.setLineDash([4, 3]);
    for (var k = -CELL; k < CELL * 2; k += 24) {
      ctx.beginPath(); ctx.moveTo(k, 0); ctx.lineTo(k + CELL, CELL); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(k, CELL); ctx.lineTo(k + CELL, 0); ctx.stroke();
    }
    ctx.setLineDash([]);
    ctx.fillStyle = 'rgba(255,255,255,0.10)';
    for (var y = 0; y < CELL; y += 24) {
      for (var x = 0; x < CELL; x += 24) {
        ctx.beginPath(); ctx.arc(x + 12, y + 12, 7, 0, Math.PI * 2); ctx.fill();
      }
    }
  });

  // ripstop nylon: a fine grid woven through it
  painter('xm_ripstop', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.14)';
    for (var k = 0; k < CELL; k += 8) { ctx.fillRect(k, 0, 1, CELL); ctx.fillRect(0, k, CELL, 1); }
    ctx.fillStyle = 'rgba(255,255,255,0.06)';
    for (k = 4; k < CELL; k += 8) ctx.fillRect(0, k, CELL, 1);
  });

  // a supply crate's label: a snowflake, a star and what is inside
  painter('xm_supply', function (ctx) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, CELL, CELL);
    ctx.strokeStyle = '#e8641e'; ctx.lineWidth = 6; ctx.strokeRect(6, 6, 116, 116);
    ctx.strokeStyle = '#1f2a4a'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    for (var k = 0; k < 3; k++) {
      var a = k * Math.PI / 3;
      ctx.beginPath(); ctx.moveTo(64 + Math.cos(a) * 26, 52 + Math.sin(a) * 26);
      ctx.lineTo(64 - Math.cos(a) * 26, 52 - Math.sin(a) * 26); ctx.stroke();
    }
    ctx.fillStyle = '#1f2a4a'; ctx.font = 'bold 15px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.fillText('SUPPLIES', 64, 104);
  });

  // a parka's front: the zip, a chest patch with the lights on it, pockets
  painter('xm_tee_parka', function (ctx) {
    ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(62, 0, 4, CELL);
    ctx.fillStyle = '#c9ced6';
    for (var y = 4; y < CELL; y += 6) ctx.fillRect(60, y, 8, 2);
    ctx.fillStyle = '#c9ced6'; ctx.fillRect(58, 14, 12, 8);
    ctx.fillStyle = '#0c1430'; ctx.fillRect(74, 16, 44, 30);
    var g = ctx.createLinearGradient(0, 46, 0, 22);
    g.addColorStop(0, 'rgba(61,255,176,0.9)'); g.addColorStop(1, 'rgba(164,90,255,0.6)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.moveTo(74, 40);
    for (var x = 74; x <= 118; x += 4) ctx.lineTo(x, 32 + Math.sin(x / 6) * 4);
    ctx.lineTo(118, 46); ctx.lineTo(74, 46); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#dfe9f2'; ctx.lineWidth = 2; ctx.strokeRect(74, 16, 44, 30);
    ctx.fillStyle = '#ffffff'; ctx.font = 'bold 8px Verdana, sans-serif'; ctx.textAlign = 'center';
    ctx.fillText('POLAR', 96, 25); ctx.fillText('EXP. 2026', 96, 54);
    ctx.strokeStyle = 'rgba(0,0,0,0.3)'; ctx.lineWidth = 2;
    ctx.strokeRect(14, 80, 36, 32); ctx.strokeRect(78, 80, 36, 32);
    ctx.fillStyle = 'rgba(223,233,242,0.85)'; ctx.fillRect(0, 70, CELL, 4);
  });

  painter('stencil_xm26', stencil({ top: 'AURORA', bottom: 'WINTERLIGHT 2026', icon: 'aurora',
                                    ink: 'rgba(61,255,176,0.95)', glow: '#3dffb0', colour: true,
                                    font: 'Georgia, serif', frame: 'round', size: 17, size2: 12 }));
  // @@ christmas painters go above this line @@

  Textures.emblems = Object.keys(emblems);

  /* The event worlds' own emblems and decals (static/js/engine/world_emblems.js)
     are registered from outside this file, with the same helpers the
     originals are drawn with. */
  Textures.registerEmblem = function (name, fn) {
    emblem(name, fn);
    if (Textures.emblems.indexOf(name) < 0) Textures.emblems.push(name);
  };
  /* A painter that comes with a world's or a place's own script (anything
     under static/js/worlds/) paints for that place: its cell is given back
     with the place's signs (dropSigns), or a session of a few dozen places
     would fill the atlas and paint over the players' faces. */
  var ofAPlace = {};
  Textures.registerPainter = function (name, fn) {
    painter(name, fn);
    var script = global.document && global.document.currentScript;
    if (script && /\/js\/worlds\//.test(script.src || '')) ofAPlace[name] = true;
  };
  Textures.ink = { inked: inked, stroked: stroked, poly: poly, circlePath: circlePath,
                   CREAM: CREAM, INK: INK };
  /* Draw an emblem onto any 2D context, ``size`` pixels square. */
  Textures.paintEmblem = function (ctx, name, x, y, size) {
    var fn = emblems[name];
    if (!fn) return false;
    ctx.save();
    ctx.translate(x || 0, y || 0);
    ctx.scale((size || CELL) / CELL, (size || CELL) / CELL);
    fn(ctx);
    ctx.restore();
    return true;
  };

  Textures.drawText = function (key, text, background, colour, fontSize) {
    if (Textures.slots['text:' + key]) return Textures.slots['text:' + key];
    var slot = allocate('text:' + key);
    var ctx = cellContext(slot, background || '#f2f3f3');
    ctx.fillStyle = colour || '#1b2a35';
    ctx.font = 'bold ' + (fontSize || 20) + 'px Verdana, sans-serif';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var words = String(text).split(' ');
    var lines = [];
    var line = '';
    words.forEach(function (w) {
      var test = line ? line + ' ' + w : w;
      if (ctx.measureText(test).width > CELL - 10 && line) { lines.push(line); line = w; }
      else line = test;
    });
    if (line) lines.push(line);
    var startY = CELL / 2 - ((lines.length - 1) * (fontSize || 20)) / 2;
    lines.forEach(function (l, i) {
      ctx.fillText(l, CELL / 2, startY + i * (fontSize || 20) * 1.05);
    });
    ctx.restore();
    painted(slot);
    return slot;
  };

  /* A sign: text the map names itself, "t~TEXT~background~colour~aspect".

     The cell is square but the sign it is printed on is not, and a decal is
     stretched over the whole face.  So the lettering is laid out at the
     sign's real proportions on a canvas of its own and then squeezed into
     the cell -- the face stretches it back out, and the letters arrive the
     shape they were drawn.  Signs are painted the first time something asks
     for one rather than at start-up, so a map's signage only spends atlas
     cells on the area that is actually being played. */
  function drawSign(key, name) {
    var bits = name.split('~');
    var text = bits[1] || '', bg = bits[2] || '#f2f3f3', fg = bits[3] || '#1b2a35';
    var aspect = Math.max(0.2, Math.min(12, parseFloat(bits[4]) || 1));
    var w = aspect >= 1 ? Math.round(CELL * aspect) : CELL;
    var h = aspect >= 1 ? CELL : Math.round(CELL / aspect);
    var scratch = document.createElement('canvas');
    scratch.width = w; scratch.height = h;
    var c = scratch.getContext('2d');
    c.fillStyle = bg; c.fillRect(0, 0, w, h);
    c.strokeStyle = 'rgba(0,0,0,0.25)'; c.lineWidth = Math.max(2, h * 0.04);
    c.strokeRect(c.lineWidth / 2, c.lineWidth / 2, w - c.lineWidth, h - c.lineWidth);
    c.fillStyle = fg;
    c.textAlign = 'center'; c.textBaseline = 'middle';
    // the largest size whose wrapped lines fit both ways
    var words = text.split(' ');
    var size = Math.floor(h * 0.78), lines = [text];
    for (; size > 8; size -= 2) {
      c.font = 'bold ' + size + 'px Verdana, sans-serif';
      lines = [];
      var line = '';
      for (var i = 0; i < words.length; i++) {
        var test = line ? line + ' ' + words[i] : words[i];
        if (c.measureText(test).width > w * 0.9 && line) { lines.push(line); line = words[i]; }
        else line = test;
      }
      if (line) lines.push(line);
      var widest = 0;
      lines.forEach(function (l) { widest = Math.max(widest, c.measureText(l).width); });
      if (widest <= w * 0.92 && lines.length * size * 1.08 <= h * 0.9) break;
    }
    c.font = 'bold ' + size + 'px Verdana, sans-serif';
    var top = h / 2 - (lines.length - 1) * size * 1.08 / 2;
    lines.forEach(function (l, k) { c.fillText(l, w / 2, top + k * size * 1.08 + size * 0.04); });
    var slot = allocate(key);
    var ctx = cellContext(slot, null);
    ctx.drawImage(scratch, 0, 0, w, h, 0, 0, CELL, CELL);
    ctx.restore();
    painted(slot);
    return slot;
  }

  /* Give back every sign's cell, and every print's that a place's own script
     paints.  A world that swaps its whole map (Last Light moves to a new area
     every round) calls this before building the new one, so four areas' worth
     of signage never has to fit in the atlas at once.  Whatever is still on
     screen asks for its sign again and gets it repainted. */
  Textures.freeCells = [];
  Textures.dropSigns = function () {
    Object.keys(Textures.slots).forEach(function (key) {
      if (key.indexOf('decal:t~') !== 0 && !(key.indexOf('decal:') === 0 && ofAPlace[key.slice(6)])) return;
      Textures.freeCells.push(Textures.slots[key].index);
      delete Textures.slots[key];
    });
  };

  Textures.decal = function (name) {
    if (!name) return null;
    var key = 'decal:' + name;
    if (Textures.slots[key]) return Textures.slots[key];
    if (name.charAt(0) === 't' && name.charAt(1) === '~') return drawSign(key, name);
    var fn = decalPainters[name];
    if (!fn) {
      if (/^plot_\d+$/.test(name)) {
        return Textures.drawText(name, 'PLOT ' + (parseInt(name.slice(5), 10) + 1),
                                 '#ffffff', '#1b2a35', 26);
      }
      return null;
    }
    var slot = allocate(key);
    var ctx = cellContext(slot, null);
    fn(ctx);
    ctx.restore();
    painted(slot);
    return slot;
  };

  Textures.faceSlot = function (itemId, data) {
    if (!itemId) return null;
    if (Textures.slots['face:' + itemId]) return Textures.slots['face:' + itemId];
    if (!data || !data.shapes) return null;
    return Textures.drawFace(itemId, data.shapes);
  };

  /* The decals worth painting up front: the ones the maps and the starter
     kit use.  The hundreds that came with the event crates are painted the
     first time something on screen asks for one (Textures.decal is lazy), so
     the atlas only ever holds what is actually being drawn. */
  var PREWARM = ['letter_R', 'skull', 'banner_red', 'banner_blue', 'burger', 'logo_block',
                 'tux', 'chevron', 'flowers', 'sigil', 'hazard', 'sign_red', 'sign_blue',
                 'sign_tycoon', 'canvas', 'felt', 'knit', 'planks', 'keyhole', 'rivets',
                 'leather', 'strands', 'fur'];
  Textures.prewarm = function () {
    ensureCanvas();
    PREWARM.forEach(function (name) { if (decalPainters[name]) Textures.decal(name); });
  };
  Textures.painters = function () { return Object.keys(decalPainters); };

  /* Name tags are their own little textures (one per player) rather than
     atlas cells, so long names stay sharp. */
  Textures.nameTag = function (gl, text, colour, sub) {
    var pad = 10;
    var canvas = document.createElement('canvas');
    var ctx = canvas.getContext('2d');
    ctx.font = 'bold 34px Verdana, sans-serif';
    var width = Math.ceil(ctx.measureText(text).width) + pad * 2;
    canvas.width = Math.max(64, width);
    canvas.height = sub ? 74 : 52;
    ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = 'rgba(10,16,24,0.55)';
    var r = 8;
    ctx.beginPath();
    ctx.moveTo(r, 0); ctx.lineTo(canvas.width - r, 0);
    ctx.quadraticCurveTo(canvas.width, 0, canvas.width, r);
    ctx.lineTo(canvas.width, canvas.height - r);
    ctx.quadraticCurveTo(canvas.width, canvas.height, canvas.width - r, canvas.height);
    ctx.lineTo(r, canvas.height); ctx.quadraticCurveTo(0, canvas.height, 0, canvas.height - r);
    ctx.lineTo(0, r); ctx.quadraticCurveTo(0, 0, r, 0);
    ctx.fill();
    ctx.font = 'bold 34px Verdana, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineWidth = 5;
    ctx.strokeStyle = 'rgba(0,0,0,0.85)';
    ctx.strokeText(text, canvas.width / 2, 26);
    ctx.fillStyle = colour || '#ffffff';
    ctx.fillText(text, canvas.width / 2, 26);
    if (sub) {
      ctx.font = 'bold 18px Verdana, sans-serif';
      ctx.fillStyle = '#e8f4ff';
      ctx.strokeText(sub, canvas.width / 2, 58);
      ctx.fillText(sub, canvas.width / 2, 58);
    }
    var texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, canvas);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    return { texture: texture, width: canvas.width, height: canvas.height,
             aspect: canvas.width / canvas.height };
  };

  /* The cells painted after version `since`, newest paint of each cell
     first, or null when the log no longer reaches back that far (or so much
     changed that one upload of everything is the cheaper way). */
  function changedSince(since) {
    var log = Textures.changes;
    if (!log.length || log[0].v > since + 1) return null;
    var seen = {}, cells = [];
    for (var i = log.length - 1; i >= 0 && log[i].v > since; i--) {
      var key = log[i].x + ',' + log[i].y;
      if (seen[key]) continue;
      seen[key] = true;
      cells.push(log[i]);
    }
    return cells.length <= MAX_CELL_UPLOADS ? cells : null;
  }

  /* Upload the atlas to `existing` (or a new texture).  A renderer passes the
     version it last uploaded as `since`, and gets only the cells painted
     after it. */
  Textures.uploadAtlas = function (gl, existing, since) {
    ensureCanvas();
    var cells = (existing && since !== undefined) ? changedSince(since) : null;
    var texture = existing || gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    if (cells) {
      for (var i = 0; i < cells.length; i++) {
        gl.texSubImage2D(gl.TEXTURE_2D, 0, cells[i].x, cells[i].y, gl.RGBA,
                         gl.UNSIGNED_BYTE,
                         Textures.ctx.getImageData(cells[i].x, cells[i].y, CELL, CELL));
      }
    } else {
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE,
                    Textures.atlasCanvas);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    }
    gl.generateMipmap(gl.TEXTURE_2D);
    return texture;
  };

  Textures.CELL = CELL;
  Textures.GRID = GRID;
  global.Textures = Textures;
})(window);
