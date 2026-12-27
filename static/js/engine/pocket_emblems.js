/* The pocket worlds' badge emblems.

   Loaded straight after world_emblems.js on every page that draws badges --
   the site's pages, the Game View and the pocket game page -- because a badge
   can turn up anywhere (a profile, a toast, somebody's chest in another
   world).  The rules are world_emblems.js's: a 128 x 128 sticker drawn with
   the same inked/stroked helpers as the originals in textures.js, the picture
   inside a circle of about 50 round (64, 64), cream (CREAM) plus one or two
   strong colours.

   The five shared badges come first (app/models/badges.py), then one section
   per world, in the order of MODULES in app/models/pocket_worlds/. */
(function (global) {
  'use strict';
  var T = global.Textures;
  if (!T || !T.registerEmblem) return;
  var I = T.ink;
  var inked = I.inked, stroked = I.stroked, circlePath = I.circlePath;
  var CREAM = I.CREAM, INK = I.INK;
  var emblem = T.registerEmblem;

  // --------------------------------------------------------- the shared five
  var GOLD = '#ffc83a', GOLD_HI = '#ffe58a', GOLD_LO = '#e0951a', SKY = '#4a9ae8', RED = '#f0483a', DENIM = '#3f6ec0';

  function star(x, y, r, turn) {
    return function (g) {
      for (var i = 0; i < 10; i++) {
        var a = (turn || 0) - Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? r * 0.52 : r;
        g[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q);
      }
      g.closePath();
    };
  }
  function box(x, y, w, h, r) {
    return function (g) {
      g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
      g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
    };
  }
  function dots(ctx, list, r, colour) {
    ctx.fillStyle = colour || INK;
    list.forEach(function (p) { ctx.beginPath(); ctx.arc(p[0], p[1], r, 0, Math.PI * 2); ctx.fill(); });
  }

  emblem('em_pk_star', function (ctx) {
    // a fat star, delighted with itself
    inked(ctx, star(64, 66, 50), GOLD);
    inked(ctx, star(64, 66, 34), GOLD_HI, 2);
    dots(ctx, [[54, 62], [74, 62]], 4.6);
    stroked(ctx, function (g) { g.arc(64, 70, 10, 0.15 * Math.PI, 0.85 * Math.PI); }, INK, 0.5);
    dots(ctx, [[45, 71], [83, 71]], 4, 'rgba(240, 90, 60, .55)');
  });

  emblem('em_pk_three', function (ctx) {
    // all three of a map's stars, the last one the biggest
    inked(ctx, star(34, 78, 27, -0.25), GOLD_LO);
    inked(ctx, star(94, 78, 27, 0.25), GOLD_LO);
    inked(ctx, star(64, 54, 38), GOLD);
    inked(ctx, star(64, 54, 22), GOLD_HI, 2);
  });

  emblem('em_pk_noog', function (ctx) {
    // the Golden Nooger, arms up, caught behind a bush
    inked(ctx, box(18, 40, 16, 34, 7), GOLD_LO, 7);
    inked(ctx, box(94, 40, 16, 34, 7), GOLD_LO, 7);
    inked(ctx, box(36, 62, 56, 38, 9), GOLD);
    inked(ctx, box(37, 18, 54, 46, 11), GOLD_HI);
    dots(ctx, [[54, 38], [74, 38]], 4.6);
    stroked(ctx, function (g) { g.moveTo(56, 50); g.lineTo(72, 50); }, INK, 0.5);
    inked(ctx, function (g) { g.moveTo(14, 112); g.arc(32, 100, 16, Math.PI, 1.85 * Math.PI); g.arc(62, 96, 18, 1.1 * Math.PI, 1.9 * Math.PI); g.arc(94, 101, 17, 1.15 * Math.PI, 2 * Math.PI); g.lineTo(114, 112); g.closePath(); }, '#4fb04a', 6);
  });

  emblem('em_pk_live', function (ctx) {
    // a phone on the air
    [[30, 0.72], [44, 0.42]].forEach(function (r) {
      [0, Math.PI].forEach(function (side) {
        ctx.save(); ctx.globalAlpha = r[1] + 0.28;
        stroked(ctx, function (g) { g.arc(64, 60, r[0], side - 0.62, side + 0.62); }, RED, 6);
        ctx.restore();
      });
    });
    inked(ctx, box(45, 18, 38, 88, 11), CREAM);
    inked(ctx, box(51, 30, 26, 58, 4), SKY, 3);
    inked(ctx, circlePath(64, 58, 9), RED, 5);
    dots(ctx, [[64, 97]], 3.4);
  });

  emblem('em_pk_pocket', function (ctx) {
    // a jeans pocket with a small world in it
    inked(ctx, circlePath(64, 46, 30), SKY);
    ctx.save();
    ctx.beginPath(); ctx.arc(64, 46, 28, 0, Math.PI * 2); ctx.clip();
    ctx.fillStyle = '#5cc862';
    [[46, 34, 15], [58, 46, 9], [84, 38, 12], [76, 26, 7]].forEach(function (b) { ctx.beginPath(); ctx.arc(b[0], b[1], b[2], 0, Math.PI * 2); ctx.fill(); });
    ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.beginPath(); ctx.ellipse(52, 28, 9, 5, -0.6, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
    inked(ctx, function (g) { g.moveTo(22, 56); g.lineTo(106, 56); g.lineTo(102, 98); g.lineTo(64, 114); g.lineTo(26, 98); g.closePath(); }, DENIM);
    ctx.save();
    ctx.setLineDash([6, 5]); ctx.lineWidth = 3; ctx.strokeStyle = GOLD;
    ctx.beginPath(); ctx.moveTo(29, 68); ctx.lineTo(99, 68); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(33, 93); ctx.lineTo(64, 106); ctx.lineTo(95, 93); ctx.stroke();
    ctx.restore();
    dots(ctx, [[30, 62], [98, 62]], 4, GOLD);
  });

  // @@ a pocket world's own emblems go above this line, a section a world @@
})(typeof window !== 'undefined' ? window : globalThis);
