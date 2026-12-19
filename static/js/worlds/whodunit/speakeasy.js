/* The Blue Parrot (app/game/maps/events/whodunit/speakeasy.py): its painted
   surfaces, its moving parts, its arrival and its picture.

   Rigs (all speakeasy_*): the band on the bandstand (and the singer at her
   microphone), couples doing the Charleston under the mirror ball and the
   ball's flecks of light going round the walls, the doorman by the door with
   the peephole, the bartender (who swaps the gin for teacups when the cops
   come), the roulette wheel, the card tables and the craps table upstairs,
   the bathtub still, Big Lou's stock ticker and his telephone, the adding
   machine in the counting room, the gramophone in his apartment, the lookout
   at his window with his field glasses, a drunk asleep in the cubby under
   the hidden stair, rats in the laundry's cellar; Sal shaving a customer,
   the barber's pole turning, the laundry's presses steaming and the washing
   on its lines; the streetcar, the L train behind the alley, the paddy
   wagon's lamps, the alley cat, the pigeons on the roof (one with a message
   on its leg), the neon across the street, rain rings in the puddles and the
   drips off the fire escape. */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2;
  var TEAL = '#1e6a6a', GOLD = '#d8a838', NAVY = '#1e2a4a', CREAM = '#efe4c8';

  // ============================================================ painters
  var T = global.Textures;
  if (T && T.registerPainter) {
    var paint = T.registerPainter;
    function text(ctx, s, x, y, font, col, align) {
      ctx.font = font; ctx.fillStyle = col; ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(s, x, y);
    }
    // the hall's runner: claret, a gold border, diamonds down the middle
    paint('speakeasy_runner', function (ctx) {
      ctx.fillStyle = '#7a1a24'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#d8a838'; ctx.fillRect(10, 0, 4, 128); ctx.fillRect(114, 0, 4, 128);
      ctx.fillStyle = '#1e4a4e'; ctx.fillRect(0, 0, 10, 128); ctx.fillRect(118, 0, 10, 128);
      for (var y = 0; y < 128; y += 32) {
        ctx.fillStyle = '#d8a838';
        ctx.beginPath(); ctx.moveTo(64, y + 4); ctx.lineTo(80, y + 16); ctx.lineTo(64, y + 28); ctx.lineTo(48, y + 16);
        ctx.closePath(); ctx.fill();
        ctx.fillStyle = '#1e4a4e';
        ctx.beginPath(); ctx.moveTo(64, y + 10); ctx.lineTo(72, y + 16); ctx.lineTo(64, y + 22); ctx.lineTo(56, y + 16);
        ctx.closePath(); ctx.fill();
      }
    });
    // black and white tiles, the barber's floor and the dance floor
    paint('speakeasy_checker', function (ctx) {
      for (var i = 0; i < 8; i++) {
        for (var j = 0; j < 8; j++) {
          ctx.fillStyle = (i + j) % 2 ? '#1a1a1e' : '#f2efe6';
          ctx.fillRect(i * 16, j * 16, 16, 16);
        }
      }
      ctx.strokeStyle = 'rgba(120,120,120,0.35)'; ctx.lineWidth = 1;
      for (var g = 0; g <= 128; g += 16) {
        ctx.beginPath(); ctx.moveTo(g, 0); ctx.lineTo(g, 128); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(0, g); ctx.lineTo(128, g); ctx.stroke();
      }
    });
    // the gaming parlor's carpet: claret, gold fans, teal chevrons
    paint('speakeasy_carpet', function (ctx) {
      ctx.fillStyle = '#6a1a24'; ctx.fillRect(0, 0, 128, 128);
      [[32, 32], [96, 32], [32, 96], [96, 96]].forEach(function (p, k) {
        ctx.fillStyle = k % 3 ? '#d8a838' : '#1e6a6a';
        ctx.beginPath(); ctx.moveTo(p[0], p[1] + 12); ctx.arc(p[0], p[1] + 12, 20, Math.PI, 0); ctx.closePath(); ctx.fill();
        ctx.strokeStyle = '#3a0a12'; ctx.lineWidth = 2;
        for (var r = 0; r < 5; r++) {
          var a = Math.PI + (r + 0.5) * Math.PI / 5;
          ctx.beginPath(); ctx.moveTo(p[0], p[1] + 12); ctx.lineTo(p[0] + Math.cos(a) * 20, p[1] + 12 + Math.sin(a) * 20); ctx.stroke();
        }
      });
      ctx.strokeStyle = '#1e6a6a'; ctx.lineWidth = 3;
      ctx.beginPath();
      for (var k = 0; k <= 8; k++) ctx.lineTo(k * 16, 64 + (k % 2 ? -6 : 6));
      ctx.stroke();
      ctx.strokeStyle = '#d8a838'; ctx.lineWidth = 2; ctx.strokeRect(2, 2, 124, 124);
    });
    // pressed tin: cream squares, a boss in each
    paint('speakeasy_tin', function (ctx) {
      ctx.fillStyle = '#d8ccb0'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 2; i++) {
        for (var j = 0; j < 2; j++) {
          var x = i * 64, y = j * 64;
          ctx.fillStyle = '#e8dcc0'; ctx.fillRect(x + 4, y + 4, 56, 56);
          ctx.fillStyle = '#b8ac90'; ctx.fillRect(x + 4, y + 58, 56, 2); ctx.fillRect(x + 58, y + 4, 2, 56);
          ctx.strokeStyle = '#a89c80'; ctx.lineWidth = 2;
          ctx.beginPath(); ctx.arc(x + 32, y + 32, 14, 0, TAU); ctx.stroke();
          ctx.beginPath(); ctx.arc(x + 32, y + 32, 6, 0, TAU); ctx.stroke();
          for (var c = 0; c < 4; c++) {
            ctx.beginPath(); ctx.arc(x + 12 + (c % 2) * 40, y + 12 + Math.floor(c / 2) * 40, 3, 0, TAU); ctx.stroke();
          }
        }
      }
    });
    // tar paper on the roof: strips, their seams, a patch or two
    paint('speakeasy_tar', function (ctx) {
      ctx.fillStyle = '#3a3a40'; ctx.fillRect(0, 0, 128, 128);
      for (var y = 0; y < 128; y += 32) {
        ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.fillRect(0, y, 128, 3);
        ctx.fillStyle = 'rgba(255,255,255,0.05)'; ctx.fillRect(0, y + 3, 128, 2);
      }
      ctx.fillStyle = '#2e2e34'; ctx.fillRect(70, 40, 30, 18);
      ctx.fillStyle = 'rgba(160,170,190,0.15)'; ctx.fillRect(14, 84, 40, 22);
    });
    // the bandstand's curtain: red velvet in folds, a gold fringe
    paint('speakeasy_curtain', function (ctx) {
      for (var x = 0; x < 128; x++) {
        var k = 0.55 + 0.45 * Math.sin(x / 128 * TAU * 6);
        ctx.fillStyle = 'rgb(' + Math.round(100 + 70 * k) + ',' + Math.round(14 + 14 * k) + ',' + Math.round(26 + 16 * k) + ')';
        ctx.fillRect(x, 0, 1, 118);
      }
      ctx.fillStyle = '#d8a838'; ctx.fillRect(0, 112, 128, 6);
      for (var f = 0; f < 128; f += 4) ctx.fillRect(f, 118, 2, 10);
      ctx.fillStyle = 'rgba(216,168,56,0.8)';
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(64, 34, 128, 0); ctx.lineTo(128, 10); ctx.quadraticCurveTo(64, 44, 0, 10);
      ctx.closePath(); ctx.fill();
    });
    // a looking glass: silver, a glint or two across it
    paint('speakeasy_mirror', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 128, 128);
      g.addColorStop(0, '#e8eef2'); g.addColorStop(0.5, '#9aa8b4'); g.addColorStop(1, '#c8d4dc');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(255,255,255,0.55)';
      ctx.beginPath(); ctx.moveTo(18, 128); ctx.lineTo(48, 128); ctx.lineTo(128, 48); ctx.lineTo(128, 18); ctx.closePath(); ctx.fill();
      ctx.fillStyle = 'rgba(255,255,255,0.35)';
      ctx.beginPath(); ctx.moveTo(60, 128); ctx.lineTo(70, 128); ctx.lineTo(128, 70); ctx.lineTo(128, 60); ctx.closePath(); ctx.fill();
    });
    // an awning's canvas (tinted by its part: stripes light and dark)
    paint('speakeasy_awning', function (ctx) {
      for (var x = 0; x < 128; x += 16) {
        ctx.fillStyle = (x / 16) % 2 ? '#ffffff' : '#9a9a9a';
        ctx.fillRect(x, 0, 16, 128);
      }
    });
    paint('speakeasy_valance', function (ctx) {
      ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#9a9a9a';
      for (var x = 0; x < 128; x += 16) {
        ctx.fillRect(x, 0, 8, 128);
      }
      ctx.globalCompositeOperation = 'destination-out';
      for (var s = 8; s < 128; s += 16) { ctx.beginPath(); ctx.arc(s, 132, 10, 0, TAU); ctx.fill(); }
      ctx.globalCompositeOperation = 'source-over';
    });
    // the Parrot's own emblem: a blue parrot on its perch in a gold ring
    paint('speakeasy_parrot', function (ctx) {
      ctx.fillStyle = '#124848'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#d8a838'; ctx.lineWidth = 6;
      ctx.beginPath(); ctx.arc(64, 60, 46, 0, TAU); ctx.stroke();
      ctx.fillStyle = '#4affe0';
      ctx.beginPath(); ctx.ellipse(58, 64, 14, 22, -0.35, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.arc(66, 40, 10, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.moveTo(50, 78); ctx.lineTo(38, 104); ctx.lineTo(46, 104); ctx.lineTo(58, 82); ctx.fill();
      ctx.fillStyle = '#f2e8c8';
      ctx.beginPath(); ctx.moveTo(74, 36); ctx.quadraticCurveTo(84, 38, 78, 48); ctx.lineTo(73, 44); ctx.fill();
      ctx.fillStyle = '#1a1a1e'; ctx.beginPath(); ctx.arc(68, 38, 2, 0, TAU); ctx.fill();
      ctx.fillStyle = '#d8a838'; ctx.fillRect(40, 86, 48, 4);
      text(ctx, 'THE BLUE PARROT', 64, 118, 'bold 11px Georgia', '#d8a838');
    });
    // the band's music stands: the Parrot's monogram
    paint('speakeasy_stand', function (ctx) {
      ctx.fillStyle = '#1a1a1e'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#d8a838'; ctx.lineWidth = 4; ctx.strokeRect(8, 8, 112, 112);
      text(ctx, 'BP', 64, 66, 'bold 58px Georgia', '#d8a838');
    });
    // the soap crates the hooch hides in
    paint('speakeasy_soap', function (ctx) {
      ctx.fillStyle = '#b89a6a'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#8a6a44'; ctx.lineWidth = 3;
      for (var y = 0; y < 128; y += 32) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(128, y); ctx.stroke(); }
      text(ctx, 'PURE', 64, 40, 'bold 26px Impact, sans-serif', '#3a2a1a');
      text(ctx, 'SOAP', 64, 72, 'bold 34px Impact, sans-serif', '#3a2a1a');
      text(ctx, 'FLAKES', 64, 102, 'bold 18px Impact, sans-serif', '#3a2a1a');
    });
    // the wireless's cloth behind its gothic arch
    paint('speakeasy_grille', function (ctx) {
      ctx.fillStyle = '#5a3a1a'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#c8a050';
      ctx.beginPath(); ctx.moveTo(20, 128); ctx.lineTo(20, 50); ctx.quadraticCurveTo(64, -10, 108, 50); ctx.lineTo(108, 128); ctx.fill();
      ctx.strokeStyle = '#8a6a30'; ctx.lineWidth = 2;
      for (var x = 28; x < 108; x += 8) { ctx.beginPath(); ctx.moveTo(x, 128); ctx.lineTo(x, 40); ctx.stroke(); }
    });
    // Sal's prices
    paint('speakeasy_prices', function (ctx) {
      ctx.fillStyle = '#f2ecd8'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#8a1a24'; ctx.lineWidth = 3; ctx.strokeRect(4, 4, 120, 120);
      text(ctx, "SAL'S", 64, 18, 'bold 16px Georgia', '#8a1a24');
      ['HAIRCUT  35c', 'SHAVE  15c', 'SINGE  25c', 'TONIC  10c', 'SHINE  5c'].forEach(function (s, i) {
        text(ctx, s, 64, 42 + i * 18, 'bold 13px Georgia', '#1a1a1e');
      });
    });
    paint('speakeasy_calendar', function (ctx) {
      ctx.fillStyle = '#f4ecd8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#1e4a4e'; ctx.fillRect(0, 0, 128, 40);
      text(ctx, 'DECEMBER', 64, 14, 'bold 14px Georgia', '#f4ecd8');
      text(ctx, '1927', 64, 31, 'bold 16px Georgia', '#d8a838');
      ctx.fillStyle = '#3a3a40'; ctx.font = '10px Georgia';
      for (var d = 0; d < 31; d++) {
        var c = (d + 4) % 7, r = Math.floor((d + 4) / 7);
        ctx.fillText(String(d + 1), 10 + c * 17, 52 + r * 15);
      }
      ctx.strokeStyle = '#b02838'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(10 + 3 * 17, 52 + 3 * 15 - 3, 8, 0, TAU); ctx.stroke();
    });
    // the loading room's chalkboard
    paint('speakeasy_deliveries', function (ctx) {
      ctx.fillStyle = '#2a3a2a'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(240,240,230,0.85)'; ctx.font = '11px "Comic Sans MS", cursive'; ctx.textAlign = 'left';
      ['DELIVERIES', 'MON  "soda"  x40', 'WED  "syrup"  x12', 'THU  "tea"  x30', 'FRI  ice', 'SAT  !! LOU !!'].forEach(function (s, i) {
        ctx.fillText(s, 8, 18 + i * 20);
      });
    });
    // the hall's letter boxes
    paint('speakeasy_mail', function (ctx) {
      ctx.fillStyle = '#b8862a'; ctx.fillRect(0, 0, 128, 128);
      for (var i = 0; i < 3; i++) {
        for (var j = 0; j < 2; j++) {
          ctx.fillStyle = '#8a6420'; ctx.fillRect(6 + i * 40, 8 + j * 60, 36, 52);
          ctx.fillStyle = '#1a1a1e'; ctx.fillRect(12 + i * 40, 20 + j * 60, 24, 4);
          ctx.fillStyle = '#f2ecd8'; ctx.fillRect(12 + i * 40, 38 + j * 60, 24, 10);
        }
      }
      ctx.fillStyle = '#1a1a1e'; ctx.font = 'bold 8px Georgia'; ctx.textAlign = 'center';
      ['ROSSI', 'SAL', 'LOU', 'LEE', '2B', 'LULU'].forEach(function (s, k) {
        ctx.fillText(s, 24 + (k % 3) * 40, 44 + Math.floor(k / 3) * 60);
      });
    });
    // a laundry parcel: brown paper, string, a ticket
    paint('speakeasy_parcel', function (ctx) {
      ctx.fillStyle = '#c8b090'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#f2ecd8'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(64, 0); ctx.lineTo(64, 128); ctx.moveTo(0, 64); ctx.lineTo(128, 64); ctx.stroke();
      ctx.fillStyle = '#c83a2a'; ctx.fillRect(74, 74, 40, 40);
      text(ctx, '27', 94, 94, 'bold 20px Georgia', '#f2ecd8');
    });
    // the race wire's board in the parlor
    paint('speakeasy_races', function (ctx) {
      ctx.fillStyle = '#1a1a1e'; ctx.fillRect(0, 0, 128, 128);
      text(ctx, 'HAWTHORNE  4th', 64, 12, 'bold 11px Georgia', '#d8a838');
      ctx.font = '10px "Courier New", monospace'; ctx.textAlign = 'left'; ctx.fillStyle = '#f2f0ea';
      [['1 LUCKY LOU', '3-1'], ['2 BATHTUB', '8-1'], ['3 DRY SPELL', '20-1'], ['4 HOT TIP', '5-2'],
       ['5 SPEAKEASY', '9-2'], ['6 COPPER', '50-1']].forEach(function (r, i) {
        ctx.fillText(r[0], 6, 32 + i * 16); ctx.fillText(r[1], 92, 32 + i * 16);
      });
    });
    // Lou's map of the wards: the blocks, the river, the lake, his pins
    paint('speakeasy_wards', function (ctx) {
      ctx.fillStyle = '#e8dcb8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#7aa8c8'; ctx.fillRect(100, 0, 28, 128);
      ctx.strokeStyle = '#7aa8c8'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(100, 40); ctx.lineTo(70, 44); ctx.lineTo(60, 70); ctx.lineTo(40, 76); ctx.lineTo(0, 74); ctx.stroke();
      ctx.strokeStyle = 'rgba(90,70,50,0.5)'; ctx.lineWidth = 1;
      for (var g = 0; g < 100; g += 12) {
        ctx.beginPath(); ctx.moveTo(g, 0); ctx.lineTo(g, 128); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(0, g); ctx.lineTo(100, g); ctx.stroke();
      }
      [[20, 20, '#c83a3a'], [52, 30, '#c83a3a'], [30, 96, '#1e2a4a'], [76, 100, '#c83a3a'], [84, 60, '#1e2a4a']].forEach(function (p) {
        ctx.fillStyle = p[2]; ctx.beginPath(); ctx.arc(p[0], p[1], 4, 0, TAU); ctx.fill();
      });
      text(ctx, 'WARDS', 50, 116, 'bold 12px Georgia', '#3a2a1a');
    });
    // Big Lou himself, in oils: fedora, jowls, cigar, diamond tie-pin
    function lou(ctx, bg) {
      ctx.fillStyle = bg; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#2a2a30';
      ctx.beginPath(); ctx.moveTo(14, 128); ctx.quadraticCurveTo(64, 70, 114, 128); ctx.fill();
      ctx.fillStyle = '#f2f0ea'; ctx.beginPath(); ctx.moveTo(52, 128); ctx.lineTo(64, 92); ctx.lineTo(76, 128); ctx.fill();
      ctx.fillStyle = '#8a1a24'; ctx.fillRect(61, 96, 6, 30);
      ctx.fillStyle = '#e8c8a0'; ctx.beginPath(); ctx.ellipse(64, 64, 24, 28, 0, 0, TAU); ctx.fill();
      ctx.fillStyle = '#1a1a1e'; ctx.fillRect(28, 36, 72, 6);
      ctx.beginPath(); ctx.moveTo(40, 38); ctx.lineTo(44, 16); ctx.lineTo(84, 16); ctx.lineTo(88, 38); ctx.fill();
      ctx.fillStyle = '#8a1a24'; ctx.fillRect(42, 32, 44, 4);
      ctx.fillStyle = '#1a1a1e'; ctx.fillRect(50, 56, 8, 4); ctx.fillRect(70, 56, 8, 4);
      ctx.fillStyle = '#6a3a1a'; ctx.fillRect(66, 78, 22, 4);
      ctx.fillStyle = '#ff8a3a'; ctx.fillRect(86, 78, 3, 4);
      ctx.fillStyle = '#cfe8ff'; ctx.beginPath(); ctx.arc(64, 110, 2.5, 0, TAU); ctx.fill();
    }
    paint('speakeasy_lou', function (ctx) { lou(ctx, '#3a2a1a'); });
    // ... and on the wall in the alley
    paint('speakeasy_wanted', function (ctx) {
      ctx.fillStyle = '#e8dcb8'; ctx.fillRect(0, 0, 128, 128);
      text(ctx, 'WANTED', 64, 14, 'bold 20px Georgia', '#1a1a1e');
      ctx.save(); ctx.translate(34, 24); ctx.scale(0.47, 0.47); lou(ctx, '#c8bc98'); ctx.restore();
      text(ctx, '"BIG LOU"', 64, 94, 'bold 14px Georgia', '#1a1a1e');
      text(ctx, '$5,000 REWARD', 64, 114, 'bold 13px Georgia', '#8a1a24');
    });
    // the rug in Lou's apartment
    paint('speakeasy_rug', function (ctx) {
      ctx.fillStyle = '#7a1a2a'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#d8a838'; ctx.lineWidth = 6; ctx.strokeRect(6, 6, 116, 116);
      ctx.strokeStyle = '#1e4a6a'; ctx.lineWidth = 3; ctx.strokeRect(16, 16, 96, 96);
      ctx.fillStyle = '#d8a838';
      ctx.beginPath(); ctx.moveTo(64, 28); ctx.lineTo(100, 64); ctx.lineTo(64, 100); ctx.lineTo(28, 64); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#1e4a6a';
      ctx.beginPath(); ctx.moveTo(64, 44); ctx.lineTo(84, 64); ctx.lineTo(64, 84); ctx.lineTo(44, 64); ctx.closePath(); ctx.fill();
    });
    // the singer's screen: cranes and blossom on silk
    paint('speakeasy_screen', function (ctx) {
      ctx.fillStyle = '#e8d4b8'; ctx.fillRect(0, 0, 128, 128);
      ctx.strokeStyle = '#5a3a24'; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(10, 128); ctx.quadraticCurveTo(40, 70, 90, 40); ctx.stroke();
      ctx.fillStyle = '#e87a9a';
      [[40, 80], [56, 62], [74, 50], [88, 42], [30, 96]].forEach(function (p) { ctx.beginPath(); ctx.arc(p[0], p[1], 5, 0, TAU); ctx.fill(); });
      ctx.fillStyle = '#ffffff';
      ctx.beginPath(); ctx.ellipse(84, 96, 14, 6, -0.3, 0, TAU); ctx.fill();
      ctx.strokeStyle = '#1a1a1e'; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(94, 92); ctx.lineTo(104, 76); ctx.stroke();
      ctx.fillStyle = '#c83a3a'; ctx.fillRect(103, 72, 4, 4);
    });
    // the billboard on the roof, over the street
    paint('speakeasy_billboard', function (ctx) {
      var g = ctx.createLinearGradient(0, 0, 0, 128);
      g.addColorStop(0, '#f6e8c0'); g.addColorStop(1, '#e8c890');
      ctx.fillStyle = g; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = '#1e6a6a';
      ctx.beginPath(); ctx.moveTo(14, 112); ctx.lineTo(14, 56); ctx.quadraticCurveTo(14, 40, 22, 36); ctx.lineTo(22, 20);
      ctx.lineTo(30, 20); ctx.lineTo(30, 36); ctx.quadraticCurveTo(38, 40, 38, 56); ctx.lineTo(38, 112); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#c83a2a'; ctx.fillRect(16, 64, 20, 22);
      text(ctx, 'TOOTSIE', 84, 34, 'bold 22px Georgia', '#c83a2a');
      text(ctx, 'SODA', 84, 62, 'bold 30px Georgia', '#1e6a6a');
      text(ctx, 'Nothing stronger!', 84, 88, 'italic 11px Georgia', '#3a2a1a');
      text(ctx, '5c', 84, 110, 'bold 18px Georgia', '#c83a2a');
    });
    // the painted ad on the block's end wall
    paint('speakeasy_ad', function (ctx) {
      ctx.fillStyle = '#e0d0a8'; ctx.fillRect(0, 0, 128, 128);
      ctx.fillStyle = 'rgba(122,58,44,0.25)';
      for (var y = 0; y < 128; y += 8) ctx.fillRect(0, y, 128, 1);
      text(ctx, "BROWNIE'S", 64, 22, 'bold 20px Georgia', '#7a1a24');
      text(ctx, 'MALTED', 64, 50, 'bold 26px Georgia', '#1e2a4a');
      text(ctx, 'MILK', 64, 78, 'bold 26px Georgia', '#1e2a4a');
      text(ctx, 'Good for the nerves!', 64, 104, 'italic 11px Georgia', '#3a2a1a');
    });
  }

  // ================================================================ rigs
  var Rigs = global.Rigs, W = global.WdRig;
  if (Rigs && W) {
    var frame = Rigs.frame, child = Rigs.child, hash = Rigs.hash;
    var person = W.person, dist = W.dist, mix = W.mix, pose = W.pose, grip = W.grip;
    var HATS = W.HATS, WEAR = W.WEAR, PROPS = W.PROPS, smooth = W.smooth;
    var Z0 = frame([0, 0, 0], 0, 1);           // the world itself, for parts placed in it
    // a raid: everybody's hands go up
    var HANDS_UP = { la: -2.9, ra: -2.9, lx: 0.25, rx: 0.25, nod: -0.15 };
    function viewerAt(ctx) {
      var v = ctx.viewer ? ctx.viewer() : null;
      return v && v.eye ? v.eye : null;
    }
    function viewerNear(ctx, p, r) {
      var e = viewerAt(ctx);
      return !!(e && dist(e, p) < r);
    }
    function twist(ctx) { return ctx.twist ? ctx.twist() : null; }
    function raid(ctx) { var tw = twist(ctx); return !!(tw && tw.on && tw.kind === 'raid'); }
    function warned(ctx) { var tw = twist(ctx); return !!(tw && tw.warn && !tw.on && tw.kind === 'raid'); }
    /* A flapper's band round the brow, a feather up at the side. */
    function flapper(pen, f, o) {
      var c = o.hatColour || '#d8a838';
      pen.part(f, 'rbox', [0, -0.3, 0], [1.56, 0.18, 1.5], c);
      if (pen.near !== false) {
        pen.part(f, 'sph', [0.66, -0.26, 0.4], [0.3, 0.3, 0.2], o.band || c);
        global.Mannequin.place(pen, f, 'feather', [0.7, -0.2, 0.3], [1.2, 1.2, 1.2], o.feather || '#f2f0ea', [0, -0.5, 0],
                               { rx: 0.15, ry: Math.PI / 2, rz: -0.35 });
      }
    }
    // the gents in their fedoras and ties (one in a dinner jacket's bow
    // tie); the girls in their feathered bands and pearls
    var SUITS = [
      { hat: HATS.fedora, hatColour: '#2a2a30', kit: [{ k: 'tie', c: '#8a1a24' }] },
      { hat: HATS.fedora, hatColour: '#6a5a4a', band: '#2a1a14', kit: [{ k: 'tie', c: '#1e4a6a' }] },
      { hat: HATS.fedora, hatColour: '#1a1a1e', band: '#8a1a24', wear: [WEAR.bowtie('#1a1a1e')] },
      { hat: HATS.fedora, hatColour: '#c8b898', kit: [{ k: 'tie', c: '#d8a838' }] }
    ];
    var DRESSES = [
      { hat: flapper, hatColour: '#1a1a1e', feather: '#f2f0ea', wear: [WEAR.pearls] },
      { hat: flapper, hatColour: '#d8a838', feather: '#c83a6a', wear: [WEAR.pearls] },
      { hat: flapper, hatColour: '#f2f0ea', feather: '#4affe0', wear: [WEAR.pearls] },
      { hat: flapper, hatColour: '#c83a3a', feather: '#1a1a1e', wear: [WEAR.pearls] }
    ];
    function cigar(pen, h) {
      pen.part(h, 'cyl', [0, 0.1, 0.3], [0.14, 0.6, 0.14], '#5a3a24', { rx: Math.PI / 2 - 0.2 });
      pen.part(h, 'cyl', [0, 0.16, 0.6], [0.15, 0.06, 0.15], '#ff6a2a', { m: 'neon', rx: Math.PI / 2 - 0.2 });
    }
    /* The double bass on its own: stood leaning (when its player's hands
       are up). */
    function bassAlone(pen, f) {
      var C = child(f, [0, 0, 0], -1.25, 0, 0.12);
      pen.part(C, 'rbox', [0, 0, 1.4], [1.9, 0.8, 1.6], '#6a3414');
      pen.part(C, 'rbox', [0, 0, 2.2], [1.3, 0.74, 0.6], '#6a3414');
      pen.part(C, 'rbox', [0, 0, 2.85], [1.5, 0.72, 1.0], '#6a3414');
      pen.part(C, 'box', [0, -0.24, 4.1], [0.22, 0.18, 2.4], '#2a1a10');
    }
    // a point along a path of world points, there and back (u 0..2)
    function along(path, u) {
      u = ((u % 2) + 2) % 2;
      var back = u > 1;
      var s = back ? 2 - u : u;
      var total = 0, i, lens = [];
      for (i = 1; i < path.length; i++) {
        var l = Math.hypot(path[i][0] - path[i - 1][0], path[i][2] - path[i - 1][2]);
        lens.push(l); total += l;
      }
      var d = s * total;
      for (i = 1; i < path.length; i++) {
        if (d <= lens[i - 1] || i === path.length - 1) {
          var k = lens[i - 1] > 0 ? Math.min(1, d / lens[i - 1]) : 0;
          var a = path[i - 1], b = path[i];
          var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + (back ? Math.PI : 0);
          return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, yaw];
        }
        d -= lens[i - 1];
      }
      return [path[0][0], path[0][1], path[0][2], 0];
    }

    /* The Blue Parrot Seven (give or take): the pianist with his back to the
       room, the drummer, the bass, the trumpet and the saxophone, and Lulu
       Belle at the microphone.  When the cops come in, everybody's hands go
       up and the music stops dead. */
    Rigs.register('speakeasy_band', function (spec, ctx) {
      var p = spec.p, played = -99, wasUp = false;
      var BAND = { wear: [WEAR.bowtie('#1a1a1e'), WEAR.waistcoat(TEAL)] };
      var LULU = { hat: flapper, hatColour: '#d8a838', feather: '#f2f0ea', wear: [WEAR.pearls], kit: [{ k: 'scarf', c: '#c83a6a' }] };
      function at(dx, dy, dz, yaw) { return frame([p[0] + dx, p[1] + dy, p[2] + dz], yaw, 1); }
      function hands(o, up) { return up ? mix(o, HANDS_UP, { aimL: null, aimR: null, hold: null, holdL: null, play: null }) : o; }
      return {
        radius: 80,
        draw: function (pen, t) {
          var up = raid(ctx);
          var beat = Math.sin(t * 6.4), sway = Math.sin(t * 3.2);
          var E = Math.PI / 2;
          // the pianist on his bench at the upright, his back to the room
          var pf = at(-0.55, 0, -4.0, -E);
          pen.part(pf, 'box', [0, 1.1, -0.1], [3.4, 0.3, 1.3], '#1a1a1e');
          pen.part(pf, 'box', [0, 0.5, -0.1], [3.0, 1.0, 0.9], '#2a2226');
          person(pen, pf, hands({ t: t, sit: 'chair', seat: 1.25, wear: [WEAR.bowtie('#1a1a1e'), WEAR.waistcoat('#1a1a1e')],
            lean: 0.08, nod: 0.25 + Math.abs(beat) * 0.08,
            aimL: grip(1, 0.45 + Math.sin(t * 1.3) * 0.25, 1.18 + Math.max(0, Math.sin(t * 9)) * 0.12, 0.08),
            aimR: grip(-1, -0.45 + Math.sin(t * 0.9) * 0.25, 1.18 + Math.max(0, Math.cos(t * 11)) * 0.12, 0.08) }, up));
          // the drummer on his stool behind the kit, a cymbal on its stand
          pen.part(Z0, 'cyl', [p[0] - 3.8, p[1] + 0.3, p[2] + 4.0], [1.0, 0.6, 1.0], '#2a2a30');
          var hit = t * 12.8;
          person(pen, at(-3.8, 0, 4.0, E), hands({ t: t, sit: 'chair', seat: 0.6, wear: BAND.wear,
            nod: 0.25 + beat * 0.08, lean: 0.12,
            aimL: grip(1, 0.7, 0.8 + Math.max(0, Math.sin(hit)) * 0.45, 0.12),
            aimR: grip(-1, -0.6, 0.8 + Math.max(0, -Math.sin(hit)) * 0.45, 0.12),
            tipL: -0.6 + Math.max(0, Math.sin(hit)) * 0.7, tip: -0.6 + Math.max(0, -Math.sin(hit)) * 0.7,
            hold: drumstick, holdL: drumstick }, up));
          pen.part(Z0, 'cyl', [p[0] - 1.6, p[1] + 2.0, p[2] + 6.8], [0.12, 4.0, 0.12], '#c8ccd4', { m: 'metal' });
          pen.part(frame([p[0] - 1.6, p[1] + 4.1, p[2] + 6.8], 0, 1), 'cyl', [0, 0, 0], [2.0, 0.06, 2.0], '#d8b040',
                   { m: 'metal', rx: up ? 0 : Math.sin(t * 12.8) * 0.12 });
          // the bass, plucked (and left standing when the hands go up)
          var bf = at(-2.4, 0, 0.8, E), bs = W.play('bass', t, 2);
          var bfr = person(pen, bf, hands(mix(bs.o, BAND, { t: t, turn: 0.3 + sway * 0.1 }), up));
          if (bfr && !up) bs.draw(pen, bfr);
          if (up) bassAlone(pen, child(bf, [-1.3, 0, 1.4], 0, 0, 0));
          // the trumpet, who stands up for his solo every so often
          var solo = !up && (t % 14) < 5;
          var tf = at(2.4, 0, -5.2, E), tr = W.play('trumpet', t, 3, { solo: solo });
          var tfr = person(pen, tf, hands(mix(tr.o, BAND, { t: t }), up));
          if (tfr && !up) tr.draw(pen, tfr);
          // the saxophone, swaying
          var sf = at(1.8, 0, 5.4, E), sx = W.play('sax', t, 4);
          var sfr = person(pen, sf, hands(mix(sx.o, BAND, { t: t, twist: sway * 0.15 }), up));
          if (sfr && !up) sx.draw(pen, sfr);
          // Lulu Belle at the microphone (its head on the stand), a hand on
          // the stand, the other going with the song
          pen.part(Z0, 'box', [p[0] + 3.8, p[1] + 5.0, p[2]], [0.45, 0.6, 0.45], '#c8ccd4', { m: 'metal' });
          var lf = at(2.7, 0, 0, E);
          person(pen, lf, hands(mix(LULU, pose('idle', t, 5), { t: t,
            aimL: [0.25, 2.25 + sway * 0.05, 1.75], ra: -0.5 - Math.max(0, Math.sin(t * 0.9)) * 1.5, rx: 0.35,
            nod: -0.12 + Math.sin(t * 1.6) * 0.08, twist: sway * 0.12, sway: sway * 0.04, lean: 0.05 }), up));
          if (pen.near && ctx.sound) {
            if (up && !wasUp) ctx.sound('wd_speakeasy_scratch', p, 0.9);
            if (!up && t - played > 4.0 && viewerNear(ctx, p, 70)) { played = t; ctx.sound('wd_speakeasy_jazz', p, 0.75); }
          }
          wasUp = up;
        }
      };
    });
    function drumstick(pen, h) { pen.part(h, 'cyl', [0, -0.05, 0.45], [0.07, 0.9, 0.07], '#d8c090', { rx: 1.25 }); }

    /* Couples doing the Charleston round the floor: kicks, swinging arms,
       turning as they go.  A raid freezes them, hands up. */
    Rigs.register('speakeasy_dancers', function (spec, ctx) {
      var n = spec.n || 4, R = spec.r || 5;
      var couples = [];
      for (var i = 0; i < n; i++) {
        couples.push({ a: i * TAU / n, dress: DRESSES[i % DRESSES.length], suit: SUITS[i % SUITS.length], ph: i * 1.3 });
      }
      return {
        radius: 60,
        draw: function (pen, t) {
          var up = raid(ctx);
          couples.forEach(function (c) {
            var ang = c.a + (up ? 0 : t * 0.12);
            var cx = spec.p[0] + Math.cos(ang) * R * 1.3, cz = spec.p[2] + Math.sin(ang) * R * 0.85;
            var spin = up ? c.ph : t * 0.7 + c.ph;
            var k = up ? 0 : Math.sin(t * 7 + c.ph);
            for (var s = 0; s < 2; s++) {
              // face to face, kicking out in turn, the arms swinging
              var yaw = spin + s * Math.PI;
              var fx = cx - Math.sin(yaw) * 1.4, fz = cz - Math.cos(yaw) * 1.4;
              var f = frame([fx, spec.p[1], fz], yaw, 1);
              var ks = s ? -k : k;
              var po = up ? HANDS_UP : { ll: ks * 0.7, rl: -ks * 0.7, la: -0.5 + ks * 0.9, ra: -0.5 - ks * 0.9,
                                         lx: 0.3, rx: 0.3, turn: ks * 0.2, twist: ks * 0.18,
                                         bob: Math.abs(k) * 0.18 - 2.0 * (1 - Math.cos(ks * 0.7)) };
              person(pen, f, mix(s ? c.dress : c.suit, po, { t: t }));
            }
          });
        }
      };
    });

    /* The mirror ball on its chain, turning, throwing flecks of light round
       the floor (fewer when the house lights are out for the raid). */
    Rigs.register('speakeasy_mirrorball', function (spec, ctx) {
      var drop = spec.drop || 5, fy = spec.floor, rx = spec.rx || 10, rz = spec.rz || 7;
      var flecks = [];
      for (var i = 0; i < 30; i++) flecks.push([hash(i * 3 + 1) * TAU, 0.2 + hash(i * 7 + 2) * 0.8]);
      return {
        radius: 70,
        draw: function (pen, t) {
          var p = spec.p, by = p[1] - drop, spin = t * 0.5;
          pen.part(Z0, 'cyl', [p[0], p[1] - (drop - 1.4) / 2, p[2]], [0.12, drop - 1.4, 0.12], '#c8ccd4', { m: 'metal' });
          var ball = frame([p[0], by, p[2]], spin, 1);
          pen.part(ball, 'sph', [0, 0, 0], [2.8, 2.8, 2.8], '#e8eef2', { dec: 'mirror', m: 'metal' });
          if (!pen.near) return;
          for (var g = 0; g < 14; g++) {
            var ga = g * 2.399, gy = Math.cos(g * 1.7) * 1.2, gr = Math.sqrt(Math.max(0, 1.96 - gy * gy));
            var tw = Math.max(0, Math.sin(t * 5 + g * 1.3));
            pen.part(ball, 'box', [Math.cos(ga) * gr, gy, Math.sin(ga) * gr], [0.3, 0.3, 0.3], '#ffffff', { m: 'neon', a: tw });
          }
          var dim = raid(ctx) ? 0.3 : 1;
          flecks.forEach(function (f, i) {
            var a = f[0] + spin, r = f[1];
            var x = p[0] + Math.cos(a) * rx * r, z = p[2] + Math.sin(a) * rz * r;
            var col = ['#ffffff', '#ff9ad8', '#9affe8', '#fff0a8'][i % 4];
            pen.part(Z0, 'box', [x, fy + 0.02, z], [0.8, 0.04, 0.8], col,
                     { m: 'neon', a: 0.5 * dim * (0.6 + 0.4 * Math.sin(t * 3 + i)) });
          });
        }
      };
    });

    /* The door into the club: a hatch in the wall on the vestibule's side
       slides back and a pair of eyes looks you over (knock, and say Joe
       sent you); inside, the doorman, arms folded, watching who comes in. */
    Rigs.register('speakeasy_doorman', function (spec, ctx) {
      var p = spec.p, asked = -99;
      // the doorman: a bowler, a tie, his hands clasped in front of him
      var BIG = { hat: 'bowler', hatColour: '#1a1a1e', kit: [{ k: 'tie', c: '#5a1a1a' }] };
      return {
        radius: 40,
        draw: function (pen, t) {
          // the hatch, beside the door on the vestibule's face of the wall
          var hx = p[0] + 0.66, hz = p[2] - 1.4, hy = p[1] + 5.4;
          var e = viewerAt(ctx);
          var close = !!(e && e[0] > p[0] && Math.abs(e[2] - (p[2] + 2.7)) < 6 && dist(e, [hx, hy, hz]) < 9);
          if (close && t - asked > 12) {
            asked = t;
            if (ctx.sound) { ctx.sound('wd_speakeasy_knock', [hx, hy, hz], 0.8); }
          }
          var open = Math.max(0, Math.min(1, (t - asked - 0.9) * 3)) * (t - asked < 6 ? 1 : 0);
          if (open > 0 && t - asked > 1.2 && t - asked < 1.3 && ctx.sound) ctx.sound('wd_speakeasy_joe', [hx, hy, hz], 0.8);
          pen.part(Z0, 'box', [hx, hy, hz], [0.08, 1.0, 2.2], '#1a1a1e');
          pen.part(Z0, 'box', [hx + 0.04, hy, hz - open * 1.6], [0.06, 1.0, 2.0], '#4a2a1a');
          if (open > 0.5) {
            // somebody behind the hatch looking you over: the blank of a
            // mannequin's head going from side to side in the slot
            var look = Math.sin(t * 2.5) * 0.35;
            pen.part(Z0, 'rbox', [hx - 0.75, hy - 0.05, hz + look], [1.4, 1.28, 1.46], global.Mannequin ? global.Mannequin.SKIN : '#e8d9b8');
          }
          // the doorman, inside, by the door
          var df = frame([p[0] - 2.2, p[1], p[2] - 2.2], 0, 1.08);
          var turn = 0;
          if (e && dist(e, [p[0] - 2.2, p[1] + 5, p[2] - 2.2]) < 14) {
            turn = Math.max(-1.1, Math.min(1.1, Math.atan2(e[0] - (p[0] - 2.2), e[2] - (p[2] - 2.2))));
          }
          person(pen, df, mix(BIG, raid(ctx) ? HANDS_UP : mix(pose('idle', t, 6), { aimL: [0, -0.2, 0.9], aimR: [0, -0.2, 0.9], turn: turn,
                                                                                spread: 0.08 }), { t: t }));
        }
      };
    });

    /* The bartender: along his bar from station to station -- shaking a
       cocktail, polishing a glass, pouring -- and when the cops come in he
       is holding a nice cup of tea. */
    Rigs.register('speakeasy_bartender', function (spec, ctx) {
      // (his stations along the bar run from dx0 to dx1 across ``p``)
      var x0 = spec.p[0] + (spec.dx0 || -8), x1 = spec.p[0] + (spec.dx1 || 8), z = spec.p[2], y = spec.p[1], shook = -99;
      var LOOK = { wear: [WEAR.bowtie('#1a1a1e'), WEAR.waistcoat('#7a1a24'), WEAR.garters('#1a1a1e')],
                   kit: [{ k: 'apron', c: '#f2f0ea' }] };
      var stations = [x0, x0 + (x1 - x0) * 0.35, x0 + (x1 - x0) * 0.7, x1];
      // the round of the stations: a walk to each (at a barman's pace) and a
      // job there -- shake, polish, pour
      var legs = [], total = 0, WORK = 4.6, V = 3.6;
      for (var i = 0; i < 4; i++) {
        var a = stations[i], b = stations[(i + 1) % 4], d = Math.abs(b - a);
        var walkT = Math.max(1.2, d / V);
        legs.push({ a: a, b: b, d: d, t0: total, walk: walkT, steps: W.strider(d, 0.42) });
        total += walkT + WORK;
      }
      return {
        radius: 50,
        draw: function (pen, t) {
          var up = raid(ctx);
          var c = ((t % total) + total) % total, leg = legs[0];
          for (var i = 0; i < 4; i++) if (c >= legs[i].t0) leg = legs[i];
          var lt = c - leg.t0, moving = !up && lt < leg.walk;
          var task = (legs.indexOf(leg) + 1) % 3;
          var x, o, yaw = 0;
          if (moving) {
            var k = smooth(lt / leg.walk);
            x = leg.a + (leg.b - leg.a) * k;
            var dir = leg.b > leg.a ? Math.PI / 2 : -Math.PI / 2;
            var turnK = smooth(Math.min(lt / 0.4, (leg.walk - lt) / 0.4, 1));
            yaw = dir * turnK;
            o = leg.steps(Math.abs(x - leg.a));
          } else {
            x = up ? leg.a + (leg.b - leg.a) * smooth(Math.min(1, lt / leg.walk)) : leg.b;
            if (up) {
              // a nice cup of tea, officer
              o = { aimL: grip(1, 0.25, 1.15), aimR: grip(-1, -0.25, 1.4), holdL: PROPS.teacup, nod: 0.1, tipL: 0 };
            } else if (task === 0) {
              var sk = Math.sin(t * 18);
              o = { aimR: grip(-1, -0.2, 2.05 + sk * 0.14), aimL: grip(1, 0.1, 2.5 + sk * 0.14), hold: PROPS.shaker, nod: -0.05 };
            } else if (task === 1) {
              o = { aimL: grip(1, 0.3, 1.35), aimR: grip(-1, -0.25 + Math.sin(t * 5) * 0.1, 1.5 + Math.cos(t * 5) * 0.08),
                    holdL: PROPS.coupe, holdColourL: '#e8f4ff', nod: 0.3 };
            } else {
              o = { aimR: grip(-1, -0.3, 1.75, 0.1), hold: PROPS.bottle, tip: 1.5, lean: 0.1, nod: 0.4, aimL: grip(1, 0.5, 1.7, 0.1),
                    holdL: PROPS.coupe };
            }
            o = mix(pose('idle', t, 4), o);
          }
          person(pen, frame([x, y, z], yaw, 1), mix(o, LOOK, { t: t }));
          if (!up && !moving && task === 0 && t - shook > 6 && pen.near && ctx.sound && viewerNear(ctx, [x, y, z], 30)) {
            shook = t; ctx.sound('wd_speakeasy_shaker', [x, y + 4, z], 0.6);
          }
        }
      };
    });

    /* The roulette wheel: spun, the ball running round its rim and dropping
       into a pocket; the croupier with his rake; a punter who wins. */
    Rigs.register('speakeasy_roulette', function (spec, ctx) {
      var p = spec.p, clicked = -99;
      // the croupier in his green eyeshade, bow tie and garters
      var CROUPIER = { hat: 'visor', hatColour: '#2a8a4a', wear: [WEAR.bowtie('#1a1a1e'), WEAR.garters('#1a1a1e')] };
      return {
        radius: 45,
        draw: function (pen, t) {
          var wx = p[0] - 2.4, wz = p[2], cyc = t % 12;
          var spin = cyc < 8 ? 3.2 * cyc - 0.2 * cyc * cyc : 12.8;
          var base = Math.floor(t / 12) * 2.1;
          pen.part(Z0, 'cyl', [wx, p[1] + 0.25, wz], [3.6, 0.5, 3.6], '#3a1a14');
          var wf = frame([wx, p[1] + 0.56, wz], base + spin, 1);
          for (var k = 0; k < 12; k++) {
            var a = k * TAU / 12;
            pen.part(child(wf, [0, 0, 0], 0, a, 0), 'box', [0, 0, 1.05], [0.5, 0.08, 0.7], k === 0 ? '#1e8a3a' : (k % 2 ? '#b02020' : '#1a1a1e'));
          }
          pen.part(wf, 'cyl', [0, 0.1, 0], [0.9, 0.2, 0.9], '#d8a838', { m: 'metal' });
          pen.part(wf, 'box', [0, 0.35, 0], [0.12, 0.5, 0.9], '#d8a838', { m: 'metal' });
          var ball;
          if (cyc < 6.5) {
            var ba = -(cyc * 5.5 - cyc * cyc * 0.3);
            ball = [wx + Math.sin(ba) * 1.55, p[1] + 0.72, wz + Math.cos(ba) * 1.55];
          } else {
            var pocket = base + spin + 0.26;
            ball = [wx + Math.sin(pocket) * 1.05, p[1] + 0.68, wz + Math.cos(pocket) * 1.05];
          }
          pen.part(Z0, 'sph', ball, [0.22, 0.22, 0.22], '#f2f0ea');
          if (cyc < 6.5 && pen.near && ctx.sound && t - clicked > 1.8 && viewerNear(ctx, p, 22)) {
            clicked = t; ctx.sound('wd_speakeasy_wheel', p, 0.5);
          }
          // chips on the layout
          for (var c = 0; c < 6; c++) {
            pen.part(Z0, 'cyl', [p[0] + 0.4 + (c % 3) * 1.2, p[1] + 0.12 + 0.1 * (c % 2), p[2] - 0.8 + Math.floor(c / 3) * 1.4],
                     [0.4, 0.2 + 0.2 * (c % 3), 0.4], ['#c83a3a', '#1e4a8a', '#f2f0ea'][c % 3]);
          }
          var floor = p[1] - 3.05;
          var cf = frame([p[0] + 1.0, floor, p[2] - 3.2], 0, 1);
          var rake = cyc > 7 && cyc < 10, rk = rake ? Math.sin((cyc - 7) / 3 * Math.PI) : 0;
          person(pen, cf, mix(CROUPIER, pose('idle', t, 2), { t: t, lean: 0.1 + rk * 0.2, nod: 0.35,
            aimR: grip(-1, -0.3, 1.25 + rk * 0.1, 0.1 + rk * 0.2), hold: PROPS.rake, tip: -0.1,
            aimL: grip(1, 0.5, 1.15, 0.1 + rk * 0.2) }));
          // a punter who wins (and cheers), and his girl leaning on the rail
          var won = cyc > 7 && cyc < 9.5;
          person(pen, frame([p[0] + 1.8, floor, p[2] + 3.4], Math.PI, 1), mix(SUITS[0], won ? pose('cheer', t, 1) :
            mix(pose('idle', t, 1), { lean: 0.15, aimL: grip(1, 0.6, 1.2, 0.15), aimR: grip(-1, -0.6, 1.2, 0.15) }), { t: t }));
          person(pen, frame([p[0] - 1.6, floor, p[2] + 3.4], Math.PI - 0.15, 1), mix(DRESSES[1], pose('idle', t, 3), won ? pose('clap', t, 3) :
            { lean: 0.1, nod: 0.25, aimL: grip(1, 0.6, 1.2, 0.1), aimR: grip(-1, -0.2, 1.3, 0.1), hold: PROPS.coupe }, { t: t }));
        }
      };
    });

    /* Four at a table, seated, their cards fanned; the deal going round, a
       hand won and the pot raked in. */
    Rigs.register('speakeasy_cards', function (spec, ctx) {
      var p = spec.p, seed = spec.seed || 0;
      var looks = [SUITS[(seed) % 4], SUITS[(seed + 1) % 4], DRESSES[(seed + 2) % 4], SUITS[(seed + 3) % 4]];
      return {
        radius: 45,
        draw: function (pen, t) {
          var floor = p[1] - 3.0, cyc = (t + seed * 3.3) % 14;
          var winner = Math.floor((t + seed * 3.3) / 14 + seed) % 4;
          if (winner === (seed + 1) % 4) winner = (winner + 1) % 4;
          for (var k = 0; k < 4; k++) {
            if (k === (seed + 1) % 4) continue;          // an empty chair: sit in
            var a = k * Math.PI / 2 + 0.78;
            var sx = p[0] + Math.cos(a) * 3.4, sz = p[2] + Math.sin(a) * 3.4;
            var yaw = Math.atan2(-Math.cos(a), -Math.sin(a));
            var f = frame([sx, floor, sz], yaw, 1);
            var won = cyc > 11 && k === winner;
            var deal = cyc < 6 && k === 0 ? Math.abs(Math.sin(t * 4)) : 0;
            // on their stools round the table, the cards fanned in the left
            // hand; the dealer dealing; the winner's arms up
            person(pen, f, mix(looks[k], { t: t, sit: 'chair', seat: 1.8 }, won ? { la: -2.75, ra: -2.75, lx: 0.3, rx: 0.3, nod: -0.2 } :
                   { nod: 0.35, lean: 0.12, holdL: PROPS.cards, tipL: 0.9,
                     aimL: grip(1, 0.3, 1.05, 0.12), aimR: grip(-1, -0.45, 0.85 + deal * 0.35, 0.12) }));
          }
          // the deal: a card at a time flying to each hand in turn
          if (cyc < 6) {
            var u = (cyc % 0.75) / 0.75, to = Math.floor(cyc / 0.75) % 4;
            if (to === (seed + 1) % 4) to = (to + 1) % 4;
            var ta = to * Math.PI / 2 + 0.78;
            var cx = p[0] + Math.cos(ta) * 2.0 * u, cz = p[2] + Math.sin(ta) * 2.0 * u;
            pen.part(frame([cx, p[1] + 0.2 + Math.sin(u * Math.PI) * 0.6, cz], t * 9, 1), 'box', [0, 0, 0], [0.5, 0.04, 0.7], '#f2f0ea');
          }
          // the pot in the middle, raked to the winner at the end
          var pot = cyc > 11 ? Math.min(1, (cyc - 11) / 1.5) : 0;
          var wa = winner * Math.PI / 2 + 0.78;
          for (var c = 0; c < 5; c++) {
            pen.part(Z0, 'cyl', [p[0] + Math.cos(wa) * 1.8 * pot + (c % 3 - 1) * 0.5, p[1] + 0.1 + 0.2 * Math.floor(c / 3),
                                 p[2] + Math.sin(wa) * 1.8 * pot + (c % 2) * 0.4], [0.45, 0.2, 0.45], ['#c83a3a', '#1e4a8a', '#f2f0ea'][c % 3]);
          }
        }
      };
    });

    /* Craps: the shooter blows on the dice, throws, they tumble the length
       of the table and bounce off the far end; the crowd leans in. */
    Rigs.register('speakeasy_dice', function (spec, ctx) {
      var p = spec.p, clacked = -99;
      return {
        radius: 40,
        draw: function (pen, t) {
          var floor = p[1] - 3.0, cyc = t % 6;
          var sx = p[0] + 4.4;
          var shooter = frame([sx, floor, p[2]], -Math.PI / 2, 1);
          var throwing = cyc < 0.6, shaking = cyc > 4.6;
          // the shooter: the dice rattled by his ear, a blow on them, thrown
          var thr = throwing ? cyc / 0.6 : 0;
          person(pen, shooter, mix(SUITS[3], pose('idle', t, 7), { t: t, lean: throwing ? 0.3 : 0.1, nod: shaking ? -0.1 : 0.25,
            ra: throwing ? -2.4 + thr * 1.6 : (shaking ? -2.5 + Math.sin(t * 20) * 0.12 : -0.4), rx: shaking ? 0.5 : 0.1,
            aimL: grip(1, 0.6, 1.15, 0.1) }));
          for (var d = 0; d < 2; d++) {
            var pos, rot;
            if (cyc < 0.6) { pos = null; }
            else if (cyc < 1.8) {
              var u = (cyc - 0.6) / 1.2;
              var x = sx - 1.6 - u * 6.2;
              if (x < p[0] - 2.6) x = 2 * (p[0] - 2.6) - x;
              pos = [x, p[1] + 0.25 + Math.abs(Math.sin(u * 9)) * 0.5 * (1 - u), p[2] - 0.5 + d * 0.9];
              rot = u * 14 + d;
            } else if (cyc < 4.6) {
              pos = [p[0] - 1.4 + d * 0.8, p[1] + 0.25, p[2] - 0.5 + d * 0.9];
              rot = d * 0.7;
            }
            if (pos) {
              pen.part(frame(pos, rot, 1), 'box', [0, 0, 0], [0.5, 0.5, 0.5], '#f2f0ea', { rx: rot * 0.7 });
              pen.part(frame(pos, rot, 1), 'box', [0, 0.26, 0], [0.12, 0.02, 0.12], '#1a1a1e', { rx: rot * 0.7 });
            }
          }
          if (cyc > 1.0 && cyc < 1.2 && t - clacked > 2 && ctx.sound && viewerNear(ctx, p, 22)) {
            clacked = t; ctx.sound('wd_speakeasy_dice', p, 0.6);
          }
          for (var k = 0; k < 2; k++) {
            // the crowd leaning in on the rail, and up when the dice land
            person(pen, frame([p[0] - 2.0 + k * 3.4, floor, p[2] + 3.2], Math.PI, 1), mix(k ? DRESSES[0] : SUITS[1], { t: t },
                   cyc > 1.8 && cyc < 3 ? pose('cheer', t, k) :
                   mix(pose('idle', t, k + 3), { lean: 0.22, nod: 0.35, aimL: grip(1, 0.65, 1.15, 0.22), aimR: grip(-1, -0.65, 1.15, 0.22) })));
          }
        }
      };
    });

    /* The bathtub gin: the tub bubbling, the copper pot steaming, the worm
       dripping into the tub, and the cook stirring with a paddle. */
    Rigs.register('speakeasy_still', function (spec, ctx) {
      var p = spec.p, pot = spec.pot, blub = -99;
      var COOK = { hat: HATS.flatcap, hatColour: '#4a3a2a', kit: [{ k: 'apron', c: '#8a8a7a' }] };
      return {
        radius: 40,
        draw: function (pen, t) {
          var water = p[1] + 2.2;
          for (var i = 0; i < 9; i++) {
            var age = (t * 0.7 + hash(i * 5 + 3)) % 1;
            pen.part(Z0, 'sph', [p[0] - 1.2 + hash(i * 7) * 2.4, water + age * 0.5, p[2] - 3.0 + hash(i * 11) * 6.0],
                     [0.3 + age * 0.3, 0.3 + age * 0.3, 0.3 + age * 0.3], '#e8f4f8', { a: 0.6 * (1 - age), m: 'glass' });
          }
          // the worm off the pot's lid to over the tub's end
          var lid = pot, end = [p[0] - 1.6, water + 2.6, p[2]];
          var n = 8;
          for (var s = 0; s < n; s++) {
            var u0 = s / n, u1 = (s + 1) / n;
            var a = [lid[0] + (end[0] - lid[0]) * u0, lid[1] + 0.6 * Math.sin(u0 * Math.PI) + (end[1] - lid[1]) * u0, lid[2]];
            var b = [lid[0] + (end[0] - lid[0]) * u1, lid[1] + 0.6 * Math.sin(u1 * Math.PI) + (end[1] - lid[1]) * u1, lid[2]];
            var mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
            var len = Math.hypot(b[0] - a[0], b[1] - a[1]);
            pen.part(Z0, 'box', mid, [len + 0.1, 0.3, 0.3], '#b8683a', { m: 'metal', rz: Math.atan2(b[1] - a[1], b[0] - a[0]) });
          }
          for (var c = 0; c < 5; c++) {
            pen.part(frame([end[0], end[1] - 0.3 - c * 0.35, end[2]], c * 0.6 + t * 0.2, 1), 'cyl', [0, 0, 0], [1.0, 0.16, 1.0], '#b8683a', { m: 'metal' });
          }
          var du = (t * 1.6) % 1;
          pen.part(Z0, 'box', [end[0], end[1] - 2.0 - du * (end[1] - 2.0 - water), end[2]], [0.1, 0.25, 0.1], '#cfe8ff', { a: 0.8 });
          for (var k = 0; k < 4; k++) {
            var ag = (t * 0.4 + k / 4) % 1;
            pen.part(Z0, 'sph', [lid[0] + Math.sin(t + k) * 0.4 * ag, lid[1] + 0.4 + ag * 4, lid[2] + Math.cos(t * 0.7 + k) * 0.4 * ag],
                     [0.8 + ag * 1.6, 0.6 + ag, 0.8 + ag * 1.6], '#f0f0f0', { a: 0.35 * (1 - ag) });
          }
          // the cook and his paddle
          // the cook working his paddle round the tub, sidling along it (a
          // step at a time with the ground he covers)
          var zc = Math.sin(t * 0.5) * 1.5, zv = Math.cos(t * 0.5) * 0.75;
          var cf = frame([p[0] + 3.4, p[1], p[2] + zc], -Math.PI / 2, 1);
          var st = Math.abs(zv) > 0.15 ? Math.sin(t * 4) * 0.12 : 0;
          var sw2 = Math.sin(t * 2);
          var cfr = person(pen, cf, mix(COOK, { t: t, lean: 0.22, nod: 0.35, twist: sw2 * 0.15, spread: 0.06 + Math.abs(st) * 0.4,
            aimR: grip(-1, -0.2 + sw2 * 0.25, 1.45, 0.22), aimL: grip(1, 0.25 + sw2 * 0.25, 0.85, 0.22) }));
          if (cfr) W.pole(pen, cfr.hand.r.p, cfr.hand.l.p, water - 1.2, 'paddle');
          if (pen.near && ctx.sound && t - blub > 2.6 && viewerNear(ctx, p, 18)) { blub = t; ctx.sound('wd_speakeasy_bubble', p, 0.5); }
        }
      };
    });

    /* Lou's stock ticker under its glass dome, the tape chattering out of it
       and over the edge of the desk to a heap on the floor. */
    Rigs.register('speakeasy_ticker', function (spec, ctx) {
      var p = spec.p, ticked = -99;
      return {
        radius: 30,
        draw: function (pen, t) {
          pen.part(Z0, 'box', [p[0], p[1] + 0.4, p[2]], [1.0, 0.8, 1.0], '#1a1a1e');
          pen.part(frame([p[0], p[1] + 1.3, p[2]], t * 6, 1), 'cyl', [0, 0, 0], [0.7, 0.12, 0.7], '#d8a838', { m: 'metal', rx: Math.PI / 2 });
          pen.part(Z0, 'sph', [p[0], p[1] + 1.4, p[2]], [1.5, 1.7, 1.5], '#e8f4ff', { m: 'glass', a: 0.3 });
          // the tape: off the dome, across the desk, over its edge, a heap
          var path = [[p[0] - 0.5, p[1] + 1.0, p[2]], [p[0] - 0.9, p[1] + 0.05, p[2] + 0.2], [p[0] - 1.6, p[1] + 0.05, p[2] + 0.4],
                      [p[0] - 1.8, p[1] - 1.5, p[2] + 0.6], [p[0] - 2.0, p[1] - 3.15, p[2] + 1.0]];
          var shift = (t * 1.5) % 1;
          for (var i = 0; i < path.length - 1; i++) {
            var a = path[i], b = path[i + 1];
            for (var s = 0; s < 3; s++) {
              var u = (s + shift) / 3;
              var q = [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
              pen.part(Z0, 'box', q, [0.3, 0.3, 0.12], '#f2ecd8', { rz: Math.atan2(b[1] - a[1], b[0] - a[0]) });
            }
          }
          for (var c = 0; c < 6; c++) {
            pen.part(frame([p[0] - 2.0 + Math.sin(c * 2.1) * 0.5, p[1] - 3.1 + c * 0.05, p[2] + 1.0 + Math.cos(c * 1.7) * 0.5], c, 1),
                     'cyl', [0, 0, 0], [0.9, 0.08, 0.9], '#f2ecd8');
          }
          if (pen.near && ctx.sound && t - ticked > 0.9 && viewerNear(ctx, p, 12)) { ticked = t; ctx.sound('wd_speakeasy_tick', p, 0.4); }
        }
      };
    });

    /* The telephone on Lou's desk, a candlestick: it rings, every so often,
       the earpiece jumping on its hook.  Nobody answers it. */
    Rigs.register('speakeasy_phone', function (spec, ctx) {
      var p = spec.p, rang = -99;
      return {
        radius: 30,
        draw: function (pen, t) {
          var cyc = t % 37, ringing = cyc < 5 && (cyc % 1.25) < 0.8;
          var jig = ringing ? Math.sin(t * 60) * 0.08 : 0;
          pen.part(Z0, 'cyl', [p[0], p[1] + 0.1, p[2]], [0.9, 0.2, 0.9], '#1a1a1e');
          pen.part(Z0, 'cyl', [p[0], p[1] + 1.0, p[2]], [0.26, 1.7, 0.26], '#1a1a1e');
          pen.part(Z0, 'cyl', [p[0], p[1] + 1.9, p[2] + 0.2], [0.5, 0.3, 0.5], '#1a1a1e', { rx: 1.2 });
          pen.part(Z0, 'box', [p[0] + 0.25, p[1] + 1.5, p[2]], [0.3, 0.12, 0.12], '#c8ccd4', { m: 'metal' });
          pen.part(Z0, 'cyl', [p[0] + 0.45 + jig, p[1] + 1.1 + Math.abs(jig), p[2]], [0.3, 0.9, 0.3], '#1a1a1e');
          if (ringing && t - rang > 1.2 && ctx.sound && viewerNear(ctx, p, 34)) { rang = t; ctx.sound('wd_speakeasy_ring', p, 0.7); }
        }
      };
    });

    /* The counting room's adding machine: the bookkeeper pulling its handle,
       the bills going from one pile to the other. */
    Rigs.register('speakeasy_adder', function (spec, ctx) {
      var p = spec.p;
      // the bookkeeper in his green eyeshade and garters
      var CLERK = { hat: 'visor', hatColour: '#2a8a4a', kit: [{ k: 'tie', c: '#1e4a6a' }], wear: [WEAR.garters('#1a1a1e')] };
      var NEAR = -1.0;                          // the machine and the bills pulled up to his side of the table
      return {
        radius: 30,
        draw: function (pen, t) {
          var pull = Math.max(0, Math.sin(t * 2.2));
          var q = [p[0], p[1], p[2] + NEAR];
          pen.part(Z0, 'box', [q[0] + 1.0, q[1] + 0.45, q[2]], [1.6, 0.9, 1.4], '#5a5e66', { m: 'metal' });
          for (var k = 0; k < 9; k++) {
            pen.part(Z0, 'box', [q[0] + 0.5 + (k % 3) * 0.35, q[1] + 0.95, q[2] - 0.35 + Math.floor(k / 3) * 0.35], [0.22, 0.1, 0.22], '#f2f0ea');
          }
          pen.part(child(frame([q[0] + 1.85, q[1] + 0.6, q[2]], 0, 1), [0, 0, 0], 0.9 - pull * 1.4, 0, 0), 'box', [0, 0.6, 0], [0.12, 1.2, 0.12], '#c8ccd4', { m: 'metal' });
          pen.part(Z0, 'cyl', [q[0] + 1.0, q[1] + 1.05, q[2] + 0.75], [0.3, 1.2, 0.3], '#f2ecd8', { rz: Math.PI / 2 });
          var u = (t * 0.6) % 1;
          for (var b = 0; b < 4; b++) pen.part(Z0, 'box', [q[0] - 1.8, q[1] + 0.1 + b * 0.12, q[2]], [1.2, 0.1, 0.6], '#5a8a4a');
          for (var c = 0; c < 3; c++) pen.part(Z0, 'box', [q[0] - 0.2, q[1] + 0.1 + c * 0.12, q[2] + 0.9], [1.2, 0.1, 0.6], '#5a8a4a');
          pen.part(Z0, 'box', [q[0] - 1.8 + u * 1.6, q[1] + 0.6 + Math.sin(u * Math.PI) * 0.5, q[2] + u * 0.9], [1.2, 0.06, 0.6], '#5a8a4a');
          // on his stool, his left hand on the handle, the right on the bills
          var floor = p[1] - 3.0;
          pen.part(Z0, 'cyl', [p[0] + 0.6, floor + 0.8, p[2] - 2.6], [1.2, 1.6, 1.2], '#5a3a24');
          var hl = Rigs.point(child(frame([q[0] + 1.85, q[1] + 0.6, q[2]], 0, 1), [0, 0, 0], 0.9 - pull * 1.4, 0, 0), [0, 1.2, 0]);
          var me = [p[0] + 0.6, floor, p[2] - 2.6];
          person(pen, frame(me, 0, 1), mix(CLERK, { t: t, sit: 'chair', seat: 1.6, lean: 0.15, nod: 0.4,
            aimL: [hl[0] - me[0], hl[1] - me[1] - 2.11, hl[2] - me[2]],
            aimR: grip(-1, -0.9 + u * 0.5, 1.0 + Math.sin(u * Math.PI) * 0.3, 0.15) }));
        }
      };
    });

    /* The gramophone in Lou's apartment: the record turning, the horn, a
       song from last year, scratchy. */
    Rigs.register('speakeasy_gramophone', function (spec, ctx) {
      var p = spec.p, sang = -99;
      return {
        radius: 30,
        draw: function (pen, t) {
          pen.part(Z0, 'box', [p[0], p[1] + 0.25, p[2]], [2.0, 0.5, 2.0], '#6a4428');
          pen.part(frame([p[0], p[1] + 0.55, p[2]], t * 3.5, 1), 'cyl', [0, 0, 0], [1.7, 0.06, 1.7], '#1a1a1e');
          pen.part(frame([p[0], p[1] + 0.56, p[2]], t * 3.5, 1), 'box', [0, 0, 0.25], [0.5, 0.06, 0.2], '#c83a3a');
          pen.part(Z0, 'box', [p[0] + 0.5, p[1] + 0.7, p[2] - 0.3], [0.12, 0.12, 1.0], '#d8b040', { m: 'metal', ry: 0.4 });
          var hf = frame([p[0] - 0.4, p[1] + 0.5, p[2] - 0.6], Math.PI * 0.25, 1);
          pen.part(hf, 'cyl', [0, 0.8, 0], [0.3, 1.6, 0.3], '#d8b040', { m: 'metal' });
          pen.part(child(hf, [0, 1.6, 0], -0.9, 0, 0), 'cone', [0, 1.0, 0], [2.4, 2.0, 2.4], '#d8b040', { m: 'metal', rx: Math.PI });
          if (pen.near && ctx.sound && t - sang > 5.2 && viewerNear(ctx, p, 26)) { sang = t; ctx.sound('wd_speakeasy_record', p, 0.6); }
        }
      };
    });

    /* Sal at work: a customer in the chair leaning back, lathered, a sheet
       round his neck; Sal with the razor, humming. */
    Rigs.register('speakeasy_barber', function (spec, ctx) {
      var p = spec.p, hummed = -99;
      // Sal in his white apron; the customer under the sheet, lathered
      var SAL = { kit: [{ k: 'apron', c: '#f6f4ee' }], wear: [WEAR.bowtie('#1a1a1e')] };
      var CUSTOMER = { wear: [WEAR.barbercape] };
      return {
        radius: 34,
        draw: function (pen, t) {
          // the customer back in the chair (its seat 2.8 up), his head back
          var cf = frame([p[0] - 0.2, p[1], p[2]], -Math.PI / 2, 1);
          var cfr = person(pen, cf, mix(CUSTOMER, { t: t, sit: 'chair', seat: 2.8, lean: -0.38, nod: -0.3,
                                                    aimL: grip(1, 0.7, 0.4), aimR: grip(-1, -0.7, 0.4) }));
          // Sal at his side with the razor at the chin
          var stroke = Math.sin(t * 2.4);
          var chin = cfr ? Rigs.point(cfr.head, [0, 0.2, 0.75]) : [p[0], p[1] + 5, p[2]];
          var sp = [p[0] - 0.5, p[1], p[2] + 1.75];
          var sy = Math.atan2(chin[0] - sp[0], chin[2] - sp[2]);
          var sf = frame(sp, sy, 1);
          person(pen, sf, mix(SAL, pose('idle', t, 8), { t: t, lean: 0.18, nod: 0.4,
            aimR: [-0.25 + stroke * 0.1, (chin[1] - sp[1]) - 2.0 + 0.1, 1.6], hold: PROPS.razor, tip: 0.3,
            aimL: [0.5, (chin[1] - sp[1]) - 2.0 + 0.3, 1.55] }));
          if (pen.near && ctx.sound && t - hummed > 7 && viewerNear(ctx, p, 22)) { hummed = t; ctx.sound('wd_speakeasy_radio', p, 0.5); }
        }
      };
    });

    /* The barber's pole: red, white and blue going round and up. */
    Rigs.register('speakeasy_barberpole', function (spec) {
      var h = spec.h || 4.3, p = spec.p;
      var COLS = ['#c8202a', '#f2f2f2', '#1e3a8a', '#f2f2f2'];
      return {
        radius: 40,
        draw: function (pen, t) {
          pen.part(Z0, 'cyl', [p[0], p[1] + h / 2, p[2]], [1.0, h, 1.0], '#e8f4ff', { m: 'glass', a: 0.3 });
          for (var s = 0; s < 4; s++) {
            for (var j = 0; j < 10; j++) {
              var a = s * TAU / 4 + j * 0.55 + t * 2.2;
              pen.part(frame([p[0] + Math.cos(a) * 0.33, p[1] + 0.25 + j * (h - 0.5) / 9, p[2] + Math.sin(a) * 0.33], -a, 1),
                       'box', [0, 0, 0], [0.24, 0.46, 0.34], COLS[s], { m: s === 1 || s === 3 ? '' : 'neon' });
            }
          }
          pen.part(Z0, 'sph', [p[0], p[1] + h + 0.15, p[2]], [0.7, 0.7, 0.7], '#d8b040', { m: 'metal' });
        }
      };
    });

    /* The laundry's presses: the lids slammed down, a gust of steam, the
       lids up again; a presser at each. */
    Rigs.register('speakeasy_press', function (spec, ctx) {
      // (each press ``dxs`` across from ``p``)
      var xs = (spec.dxs || [0]).map(function (d) { return spec.p[0] + d; }), z = spec.p[2], y = spec.p[1], hissed = -99;
      var WORKER = { hat: HATS.flatcap, hatColour: '#2a2a30', kit: [{ k: 'apron', c: '#f2f0ea' }] };
      return {
        radius: 40,
        draw: function (pen, t) {
          xs.forEach(function (x, i) {
            var cyc = (t * 0.45 + i * 0.33) % 1;
            var lift = cyc < 0.5 ? Math.min(1, cyc * 6) : Math.max(0, 1 - (cyc - 0.5) * 8);
            var hinge = frame([x, y + 3.6, z - 1.2], 0, 1);
            pen.part(child(hinge, [0, 0, 0], -lift * 0.9, 0, 0), 'box', [0, 0.25, 1.2], [3.0, 0.5, 2.4], '#a8acb4', { m: 'metal' });
            if (cyc > 0.62 && cyc < 0.95) {
              var ag = (cyc - 0.62) / 0.33;
              for (var k = 0; k < 3; k++) {
                pen.part(Z0, 'sph', [x - 1 + k, y + 4.0 + ag * 3, z + Math.sin(k + t) * 0.4], [1.0 + ag * 1.4, 0.8 + ag, 1.0 + ag * 1.4],
                         '#f4f4f4', { a: 0.45 * (1 - ag) });
              }
            }
            // the presser with both hands on the lid's front edge
            var ea = lift * 0.9, ey = 3.6 + 0.25 + 2.4 * Math.sin(ea) - 2.0, ez = 2.6 - (-1.2 + 2.4 * Math.cos(ea));
            person(pen, frame([x, y, z + 2.6], Math.PI, 1), mix(WORKER, { t: t, seed: i, lean: 0.12 - lift * 0.12, nod: 0.3 - lift * 0.4,
              aimL: [0.55, ey, ez], aimR: [-0.55, ey, ez] }));
            if (cyc > 0.62 && cyc < 0.66 && pen.near && ctx.sound && t - hissed > 1.5 && viewerNear(ctx, [x, y, z], 20)) {
              hissed = t; ctx.sound('wd_speakeasy_hiss', [x, y + 4, z], 0.4);
            }
          });
        }
      };
    });

    /* Washing on the lines: shirts and sheets, swinging in the wind (and
       hardly at all on the line indoors). */
    Rigs.register('speakeasy_laundry', function (spec) {
      var lines = spec.lines || [];
      var COLS = ['#f2f0ea', '#e8e0d0', '#c8d8e8', '#f2e8e8', '#e8e8f0', '#d8c8b0'];
      return {
        radius: 90,
        at: spec.p,
        draw: function (pen, t) {
          lines.forEach(function (ln, li) {
            var a = ln[0], b = ln[1];
            var len = Math.hypot(b[0] - a[0], b[2] - a[2]);
            if (pen.away(a) > 160) return;
            var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
            var indoor = li === 3, n = Math.floor(len / 2.6);
            for (var k = 0; k < n; k++) {
              var u = (k + 0.5) / n;
              var q = [a[0] + (b[0] - a[0]) * u, a[1] - 0.05, a[2] + (b[2] - a[2]) * u];
              var swing = Math.sin(t * (indoor ? 0.6 : 1.8) + k * 1.1 + li) * (indoor ? 0.06 : 0.35);
              var f = child(frame(q, yaw, 1), [0, 0, 0], 0, 0, swing);
              var col = COLS[(k + li) % COLS.length];
              if ((k + li) % 3 === 0) {
                pen.part(f, 'box', [0, -1.6, 0], [0.08, 3.2, 2.2], col);
              } else {
                pen.part(f, 'box', [0, -0.9, 0], [0.1, 1.6, 1.4], col);
                pen.part(f, 'box', [0, -0.35, 0.95], [0.1, 0.5, 0.6], col, { rx: -0.6 });
                pen.part(f, 'box', [0, -0.35, -0.95], [0.1, 0.5, 0.6], col, { rx: 0.6 });
              }
              pen.part(f, 'box', [0, -0.02, 0.5], [0.12, 0.3, 0.1], '#a07a52');
            }
          });
        }
      };
    });

    /* The lookout at his window with his field glasses, watching the street;
       when he spots the cops he turns round and leans on the buzzer. */
    Rigs.register('speakeasy_lookout', function (spec, ctx) {
      var p = spec.p, buzzed = -99, LOOK = { hat: HATS.fedora, hatColour: '#5a4a3a', kit: [{ k: 'tie', c: '#1a1a1e' }] };
      return {
        radius: 40,
        draw: function (pen, t) {
          var alarm = warned(ctx);
          var yaw = alarm ? Math.PI : Math.sin(t * 0.35) * 0.5;
          var f = frame(p, yaw, 1);
          // the field glasses up on the street; on the alarm he turns round,
          // leaning on the buzzer and waving the house down
          person(pen, f, mix(LOOK, { t: t }, alarm ? { aimR: grip(-1, -0.4, 1.5, 0.15), lean: 0.15, la: -2.6 + Math.sin(t * 12) * 0.3, lx: 0.4 } :
                             mix(pose('idle', t, 2), { aimL: [0.18, 2.8, 1.3], aimR: [-0.18, 2.8, 1.3], hold: 'binoculars', nod: 0.05 })));
          if (alarm && t - buzzed > 8 && ctx.sound && viewerNear(ctx, p, 60)) { buzzed = t; ctx.sound('wd_speakeasy_buzzer', p, 0.8); }
        }
      };
    });

    /* A drunk, asleep in the cubby under the hidden stair, his bottle in
       his lap; the Zs going up. */
    Rigs.register('speakeasy_drunk', function (spec, ctx) {
      // asleep on the floor against the wall, his hat over his eyes
      var p = spec.p, snored = -99, LOOK = { hat: W.tipped(HATS.fedora, 0.45), hatColour: '#4a3a2a', kit: [{ k: 'tie', c: '#8a1a24' }] };
      return {
        radius: 25,
        draw: function (pen, t) {
          var breathe = Math.sin(t * 1.4);
          var f = frame([p[0], p[1], p[2] - 0.6], 0.3, 1);
          person(pen, f, mix(LOOK, { t: t, sit: 'ground', seat: 0, lk: 0, rk: 0.9, lean: -0.3 + breathe * 0.03,
            nod: 0.45 + breathe * 0.06, tilt: 0.25, turn: 0.3, aimR: [-0.35, 0.55, 1.2], hold: PROPS.bottle, tip: 0.9,
            aimL: [1.2, -0.1, 0.6] }));
          if (!pen.near) return;
          for (var k = 0; k < 3; k++) {
            var ag = (t * 0.35 + k / 3) % 1, s = 0.3 + ag * 0.4;
            var z = frame([p[0] + 0.6 + ag * 1.2, p[1] + 5.6 + ag * 3.0, p[2] + 0.3], 0.3, s);
            var a = 0.8 * (1 - ag);
            pen.part(z, 'box', [0, 0.6, 0], [1.0, 0.16, 0.06], '#f2f0ea', { a: a });
            pen.part(z, 'box', [0, -0.6, 0], [1.0, 0.16, 0.06], '#f2f0ea', { a: a });
            pen.part(z, 'box', [0, 0, 0], [0.16, 1.4, 0.06], '#f2f0ea', { a: a, rz: -0.75 });
          }
          if (ctx.sound && t - snored > 3.6 && viewerNear(ctx, p, 14)) { snored = t; ctx.sound('wd_speakeasy_snore', p, 0.6); }
        }
      };
    });

    /* Rats along the cellar's walls: a dash, a stop, a sniff. */
    Rigs.register('speakeasy_rats', function (spec, ctx) {
      var path = spec.path || [spec.p, spec.p], squeaked = -99;
      return {
        radius: 40,
        at: spec.p,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var i = 0; i < 3; i++) {
            var s = t * 0.35 + i * 0.7;
            var step = Math.floor(s), fr = s - step;
            var u = (step + Math.min(1, fr * 3)) * 0.08 + i * 0.6;
            var q = along(path, u);
            var f = frame([q[0], q[1], q[2]], q[3], 1);
            var sniff = fr > 0.4 ? Math.sin(t * 20) * 0.06 : 0;
            pen.part(f, 'box', [0, 0.25, 0], [0.5, 0.4, 0.95], '#5a5a60');
            pen.part(f, 'box', [0, 0.3, 0.6 + sniff], [0.32, 0.28, 0.4], '#6a6a70');
            pen.part(f, 'box', [0, 0.32, 0.84 + sniff], [0.1, 0.1, 0.1], '#e8a0a8');
            pen.part(f, 'box', [-0.13, 0.48, 0.5], [0.1, 0.14, 0.04], '#e8a0a8');
            pen.part(f, 'box', [0.13, 0.48, 0.5], [0.1, 0.14, 0.04], '#e8a0a8');
            pen.part(child(f, [0, 0.2, -0.45], 0, Math.sin(t * 6 + i) * 0.4, 0), 'box', [0, 0, -0.5], [0.07, 0.07, 1.0], '#d89098');
          }
          if (ctx.sound && t - squeaked > 9 && viewerNear(ctx, spec.p, 14)) { squeaked = t; ctx.sound('wd_speakeasy_squeak', spec.p, 0.5); }
        }
      };
    });

    /* The Halsted streetcar: red and cream, lit inside, its trolley pole
       sparking on the wire, along the street one way and then back. */
    Rigs.register('speakeasy_streetcar', function (spec, ctx) {
      var S = spec.span || 100, wire = spec.wire || 18, L = 28, rang = -99;
      return {
        radius: S + 120,
        at: spec.p,
        draw: function (pen, t) {
          var cyc = t % 46, dir = 0, u = 0;
          if (cyc < 13) { dir = 1; u = cyc / 13; } else if (cyc > 23 && cyc < 36) { dir = -1; u = (cyc - 23) / 13; }
          if (!dir) return;
          var x = spec.p[0] + dir * (-S - 30 + u * (2 * S + 60));
          var f = frame([x, spec.p[1], spec.p[2]], dir > 0 ? Math.PI / 2 : -Math.PI / 2, 1);
          if (pen.away([x, 6, spec.p[2]]) > 400) return;
          pen.part(f, 'box', [0, 3.3, 0], [7.8, 4.2, L], '#a8282a');
          pen.part(f, 'box', [0, 7.4, 0], [7.8, 4.0, L], '#efe4c8');
          pen.part(f, 'box', [0, 9.8, 0], [7.2, 0.8, L - 1.0], '#5a5a60');
          pen.part(f, 'box', [0, 5.45, 0], [7.9, 0.3, L + 0.1], '#d8a838', { m: 'metal' });
          for (var e = -1; e <= 1; e += 2) {
            pen.part(f, 'box', [0, 5.2, e * (L / 2 + 0.5)], [7.0, 8.4, 1.0], '#a8282a');
            pen.part(f, 'box', [0, 7.6, e * (L / 2 + 1.02)], [5.0, 2.4, 0.06], '#ffe8a8', { m: 'neon', a: 0.85 });
          }
          pen.part(f, 'sph', [0, 3.4, L / 2 + 1.1], [1.0, 1.0, 1.0], '#fff8d0', { m: 'neon' });
          pen.part(f, 'box', [0, 9.0, L / 2 + 1.04], [3.6, 0.9, 0.06], '#1a1a1e');
          for (var w = 0; w < 7; w++) {
            var wz = -L / 2 + 2.6 + w * 3.8;
            for (var sd = -1; sd <= 1; sd += 2) {
              pen.part(f, 'box', [sd * 3.92, 7.6, wz], [0.06, 2.4, 2.8], '#ffe8a8', { m: 'neon', a: 0.9 });
              if ((w + sd) % 3 !== 0) pen.part(f, 'box', [sd * 3.6, 7.3, wz + 0.3], [0.6, 1.8, 0.9], '#2a2a30');
            }
          }
          for (var bz = -1; bz <= 1; bz += 2) pen.part(f, 'box', [0, 0.7, bz * (L / 2 - 5)], [6.0, 1.4, 5.0], '#1a1a1e');
          // the pole, up to the wire, sparking
          var zr = -L / 2 + 3, dy = wire - 10.2, dz = 7;
          var len = Math.hypot(dy, dz);
          pen.part(child(f, [0, 10.2, zr], Math.atan2(dz, dy), 0, 0), 'box', [0, len / 2, 0], [0.14, len, 0.14], '#2a2a30');
          if (hash(Math.floor(t * 9)) > 0.6) {
            pen.part(f, 'sph', [0, wire, zr + dz], [0.6, 0.6, 0.6], '#cfe8ff', { m: 'neon' });
          }
          if (ctx.sound && t - rang > 10 && viewerNear(ctx, [x, 4, spec.p[2]], 70)) {
            rang = t; ctx.sound('wd_speakeasy_bell', [x, 4, spec.p[2]], 0.8);
            ctx.sound('wd_speakeasy_rumble', [x, 4, spec.p[2]], 0.6);
          }
        }
      };
    });

    /* The L: three cars on the elevated behind the alley, roaring past at
       speed, windows lit, sparks off the third rail. */
    Rigs.register('speakeasy_el', function (spec, ctx) {
      var S = spec.span || 110, roared = -99;
      return {
        radius: S + 200,
        at: spec.p,
        draw: function (pen, t) {
          var cyc = t % 38, dir = 0, u = 0;
          if (cyc < 9) { dir = 1; u = cyc / 9; } else if (cyc > 19 && cyc < 28) { dir = -1; u = (cyc - 19) / 9; }
          if (!dir) return;
          var head = spec.p[0] + dir * (-S - 60 + u * (2 * S + 120));
          for (var c = 0; c < 3; c++) {
            var x = head - dir * c * 16.4;
            var f = frame([x, spec.p[1], spec.p[2]], Math.PI / 2, 1);
            pen.part(f, 'box', [0, 2.4, 0], [6.6, 3.6, 15.6], '#3a5a3a');
            pen.part(f, 'box', [0, 5.6, 0], [6.6, 2.8, 15.6], '#c8c0a0');
            pen.part(f, 'box', [0, 7.3, 0], [6.0, 0.6, 15.0], '#3a3a40');
            for (var w = 0; w < 5; w++) {
              for (var sd = -1; sd <= 1; sd += 2) {
                pen.part(f, 'box', [sd * 3.32, 5.6, -6 + w * 3], [0.06, 1.8, 2.0], '#ffe8a8', { m: 'neon', a: 0.9 });
              }
            }
            pen.part(f, 'box', [0, 0.4, 0], [5.0, 0.8, 13.0], '#1a1a1e');
            if (hash(Math.floor(t * 11) + c * 7) > 0.7) {
              pen.part(Z0, 'sph', [x + (hash(c + Math.floor(t * 11)) - 0.5) * 10, spec.p[1] + 0.3, spec.p[2] + 2.6], [0.7, 0.7, 0.7], '#cfe8ff', { m: 'neon' });
            }
          }
          pen.part(Z0, 'sph', [head + dir * 8.0, spec.p[1] + 3.0, spec.p[2]], [1.0, 1.0, 1.0], '#fff8d0', { m: 'neon' });
          if (ctx.sound && t - roared > 8 && viewerNear(ctx, [head, spec.p[1], spec.p[2]], 140)) {
            roared = t; ctx.sound('wd_speakeasy_el', [head, spec.p[1], spec.p[2]], 0.9);
          }
        }
      };
    });

    /* The paddy wagon's lamps; in a raid its red lamp flashing, its gong,
       and a cop at its back door with his night stick. */
    Rigs.register('speakeasy_wagon', function (spec, ctx) {
      var p = spec.p, L = spec.len || 14, D = spec.wide || 7.6, gonged = -99, was = false;
      var x0 = p[0] - L / 2, x1 = p[0] + L / 2;
      return {
        radius: 60,
        draw: function (pen, t) {
          var up = raid(ctx);
          for (var s = -1; s <= 1; s += 2) {
            pen.part(Z0, 'sph', [x1 + 4.1, 3.0, p[2] + s * (D / 2 - 1.0)], [0.8, 0.8, 0.8], '#fff4c8', { m: 'neon' });
          }
          var flash = up && Math.sin(t * 10) > 0;
          pen.part(Z0, 'cyl', [x1 + 2.0, 6.9, p[2]], [0.9, 0.6, 0.9], flash ? '#ff3a2a' : '#6a1a14', { m: flash ? 'neon' : '' });
          pen.part(Z0, 'cyl', [x1 + 4.06, 4.2, p[2]], [1.2, 0.08, 1.2], '#d8b040', { m: 'metal', rz: Math.PI / 2 });
          if (up) {
            var tap = Math.max(0, Math.sin(t * 4));
            // the copper at the wagon's back door, his night stick slapping
            // into his palm
            person(pen, frame([x0 - 2.0, 0, p[2] + 1.6], -Math.PI / 2, 1), mix(W.ROLES.copper, pose('idle', t, 9), { t: t,
              aimR: grip(-1, -0.25, 1.0 + tap * 0.35), hold: PROPS.nightstick, tip: 0.2 + tap * 0.4, aimL: grip(1, 0.3, 1.0) }));
            if (!was && ctx.sound && viewerNear(ctx, p, 120)) { gonged = t; ctx.sound('wd_speakeasy_gong', p, 0.9); }
          }
          was = up;
        }
      };
    });

    /* The alley cat on the lid of the bin, tail going, eyes shining; walk up
       to it and it's off down the alley, and back when you've gone. */
    Rigs.register('speakeasy_cat', function (spec, ctx) {
      var p = spec.p, st = { mode: 'sit', since: -99 }, away = [p[0] - 9.0, 0, p[2] - 4.0];
      function cat(pen, f, t, sitting) {
        pen.part(f, 'box', [0, sitting ? 0.55 : 0.5, sitting ? -0.1 : 0], [0.6, sitting ? 0.9 : 0.55, sitting ? 0.9 : 1.4], '#1a1a1e');
        pen.part(f, 'box', [0, sitting ? 1.2 : 0.85, sitting ? 0.25 : 0.8], [0.62, 0.5, 0.5], '#1a1a1e');
        pen.part(f, 'box', [-0.2, sitting ? 1.55 : 1.2, sitting ? 0.25 : 0.8], [0.14, 0.24, 0.1], '#1a1a1e');
        pen.part(f, 'box', [0.2, sitting ? 1.55 : 1.2, sitting ? 0.25 : 0.8], [0.14, 0.24, 0.1], '#1a1a1e');
        var blink = (t % 4) < 0.15 ? 0.02 : 0.1;
        pen.part(f, 'box', [-0.14, sitting ? 1.25 : 0.9, sitting ? 0.51 : 1.06], [0.1, blink, 0.04], '#b8ff4a', { m: 'neon' });
        pen.part(f, 'box', [0.14, sitting ? 1.25 : 0.9, sitting ? 0.51 : 1.06], [0.1, blink, 0.04], '#b8ff4a', { m: 'neon' });
        var tail = child(f, [0, sitting ? 0.2 : 0.6, sitting ? -0.55 : -0.7], sitting ? -0.4 : -0.9, Math.sin(t * 2.2) * 0.6, 0);
        pen.part(tail, 'box', [0, 0, -0.5], [0.12, 0.12, 1.0], '#1a1a1e');
      }
      return {
        radius: 30,
        draw: function (pen, t) {
          if (!pen.near) return;
          var e = viewerAt(ctx);
          if (st.mode === 'sit' && e && dist(e, p) < 7) {
            st.mode = 'run'; st.since = t;
            if (ctx.sound) ctx.sound('wd_speakeasy_meow', p, 0.7);
          } else if (st.mode === 'away' && t - st.since > 18 && !(e && dist(e, p) < 12)) {
            st.mode = 'back'; st.since = t;
          }
          var u;
          if (st.mode === 'sit') {
            cat(pen, frame(p, 0.4 + Math.sin(t * 0.3) * 0.3, 1), t, true);
          } else if (st.mode === 'run' || st.mode === 'back') {
            u = Math.min(1, (t - st.since) / 1.4);
            var from = st.mode === 'run' ? p : away, to = st.mode === 'run' ? away : p;
            var q = [from[0] + (to[0] - from[0]) * u, from[1] + (to[1] - from[1]) * u + Math.sin(u * Math.PI) * 1.2,
                     from[2] + (to[2] - from[2]) * u];
            cat(pen, frame(q, Math.atan2(to[0] - from[0], to[2] - from[2]), 1), t * 3, false);
            if (u >= 1) { st.mode = st.mode === 'run' ? 'away' : 'sit'; st.since = t; }
          } else {
            cat(pen, frame(away, -0.8, 1), t, true);
          }
        }
      };
    });

    /* Pigeons on the roof of the loft, walking and pecking; one of them, a
       tube on its leg, goes off over the street now and then with a
       message, and comes back. */
    Rigs.register('speakeasy_pigeons', function (spec, ctx) {
      var p = spec.p, cooed = -99;
      function bird(pen, f, t, flying, tube) {
        pen.part(f, 'box', [0, 0.3, 0], [0.5, 0.45, 0.85], '#8a8e9a');
        pen.part(f, 'box', [0, 0.62, 0.4 + (flying ? 0 : Math.max(0, Math.sin(t * 6)) * 0.12)], [0.3, 0.34, 0.32], '#5a7a6a');
        pen.part(f, 'box', [0, 0.6, 0.62], [0.08, 0.08, 0.14], '#e8c070');
        pen.part(f, 'box', [0, 0.32, -0.55], [0.4, 0.1, 0.4], '#6a6e7a');
        if (tube) pen.part(f, 'cyl', [0.12, 0.05, 0], [0.12, 0.3, 0.12], '#c83a2a');
        if (flying) {
          var flap = Math.sin(t * 16) * 0.8;
          pen.part(child(f, [0.25, 0.45, 0], 0, 0, flap), 'box', [0.6, 0, 0], [1.2, 0.06, 0.6], '#9a9eaa');
          pen.part(child(f, [-0.25, 0.45, 0], 0, 0, -flap), 'box', [-0.6, 0, 0], [1.2, 0.06, 0.6], '#9a9eaa');
        }
      }
      return {
        radius: 140,
        draw: function (pen, t) {
          var top = p[1] + 0.4;
          for (var i = 0; i < 5; i++) {
            var w = Math.sin(t * 0.3 + i * 1.7);
            var q = [p[0] - 3.0 + i * 1.4 + w * 0.6, top, p[2] - 1.6 + (i % 2) * 2.2];
            bird(pen, frame(q, w > 0 ? 1.2 + i : -1.0 - i, 1), t + i, false, false);
          }
          var cyc = t % 40, m;
          if (cyc < 14) {
            var u = cyc / 14, a = u * TAU;
            m = [p[0] - Math.sin(a) * 18, top + Math.sin(u * Math.PI) * 14, p[2] + (1 - Math.cos(a)) * 34];
            bird(pen, frame(m, Math.atan2(-Math.cos(a), Math.sin(a)) + Math.PI, 1.1), t, true, true);
          } else {
            m = [p[0] + 3.4, top, p[2] + 1.6];
            bird(pen, frame(m, 2.4, 1.1), t, false, true);
          }
          if (ctx.sound && t - cooed > 6 && viewerNear(ctx, p, 18)) { cooed = t; ctx.sound('wd_speakeasy_coo', p, 0.5); }
        }
      };
    });

    /* The neon across the street: a glow over each sign, flickering; the
       HOTEL's T forever going out; bulbs chasing round DANCING and the
       TALKIES. */
    Rigs.register('speakeasy_neon', function (spec, ctx) {
      var signs = spec.signs || [];
      return {
        radius: 400,
        at: spec.p,
        draw: function (pen, t) {
          signs.forEach(function (s, i) {
            var x = s[0], y = s[1], z = s[2], w = s[3], h = s[4], col = s[5];
            if (pen.away([x, y, z]) > 300) return;
            var fl = 0.75 + 0.25 * Math.sin(t * (7 + i) + i) * Math.sin(t * 3.1 + i * 2);
            pen.part(Z0, 'box', [x, y, z - 0.35], [w + 1.6, h + 1.2, 0.06], col, { m: 'neon', a: 0.12 * fl });
            if (i === 0) {
              var pitch = h * 0.86, k = 2;
              if ((t % 5) < 0.9 && Math.sin(t * 40) > -0.3) {
                pen.part(Z0, 'box', [x + w / 2 - pitch * (k + 0.5), y, z - 0.33], [pitch * 0.9, h * 0.95, 0.04], '#1a1a20');
              }
            }
            if (i === 2 || i === 4) {
              var bw = w + 2.4, bh = h + 2.0, per = 2 * (bw + bh), n = Math.floor(per / 1.0);
              for (var b = 0; b < n; b++) {
                var d = b / n * per, bx, by;
                if (d < bw) { bx = -bw / 2 + d; by = bh / 2; }
                else if (d < bw + bh) { bx = bw / 2; by = bh / 2 - (d - bw); }
                else if (d < 2 * bw + bh) { bx = bw / 2 - (d - bw - bh); by = -bh / 2; }
                else { bx = -bw / 2; by = -bh / 2 + (d - 2 * bw - bh); }
                var lit = (b + Math.floor(t * 8)) % 3 === 0;
                pen.part(Z0, 'sph', [x + bx, y + by, z - 0.2], [0.4, 0.4, 0.4], lit ? '#fff4c0' : '#5a5040', { m: lit ? 'neon' : '' });
              }
            }
          });
        }
      };
    });

    /* Rings spreading on the puddles in the rain. */
    Rigs.register('speakeasy_puddles', function (spec) {
      var pts = spec.pts || [], sizes = spec.sizes || [];
      return {
        radius: 200,
        at: spec.p,
        draw: function (pen, t) {
          pts.forEach(function (q, i) {
            if (pen.away(q) > 70) return;
            var sz = sizes[i] || [3, 2];
            for (var k = 0; k < 3; k++) {
              var ph = t * 0.9 + hash(i * 13 + k * 5), cyc = Math.floor(ph), ag = ph - cyc;
              var rx = (hash(cyc * 7 + i * 3 + k) - 0.5) * (sz[0] - 1.2), rz = (hash(cyc * 11 + i * 5 + k) - 0.5) * (sz[1] - 1.2);
              var r = 0.2 + ag * 1.3;
              pen.part(Z0, 'cyl', [q[0] + rx, q[1] + 0.01, q[2] + rz], [r, 0.02, r], '#cfe8ff', { a: 0.45 * (1 - ag) });
            }
          });
        }
      };
    });

    /* Water dripping off the fire escape's landings and the awnings. */
    Rigs.register('speakeasy_drips', function (spec) {
      var pts = spec.pts || [];
      return {
        radius: 120,
        at: spec.p,
        draw: function (pen, t) {
          pts.forEach(function (q, i) {
            if (pen.away(q) > 60) return;
            for (var k = 0; k < 2; k++) {
              var u = (t * (0.8 + hash(i) * 0.4) + hash(i * 3 + k) + k * 0.5) % 1;
              var y = q[1] - u * u * q[1];
              pen.part(Z0, 'box', [q[0] + (k - 0.5) * 0.6, y, q[2]], [0.1, 0.4, 0.1], '#cfe8ff', { a: 0.6 });
            }
          });
        }
      };
    });
  }

  // ============================================================== sounds
  var GA = global.GameAudio;
  if (GA && GA.register) {
    GA.register('wd_speakeasy_jazz', function (vol) {
      // four bars of hot jazz: a walking bass, a muted horn's riff, brushes
      var bass = [98, 123, 147, 165, 175, 165, 147, 123, 110, 139, 165, 185, 196, 185, 165, 139];
      bass.forEach(function (f, i) {
        this.later(i * 250, function () {
          this.tone({ type: 'triangle', freq: f, dur: 0.24, gain: 0.07 * vol });
          this.noise({ filter: 'highpass', freq: 6000, dur: 0.06, gain: (i % 2 ? 0.02 : 0.035) * vol });
        });
      }, this);
      var riff = [[0, 392], [375, 466], [500, 523], [875, 466], [1000, 392], [1500, 587], [1750, 523], [2125, 466],
                  [2500, 392], [2875, 349], [3000, 392], [3500, 466], [3625, 392]];
      riff.forEach(function (r) {
        this.later(r[0], function () {
          this.tone({ type: 'square', freq: r[1], freqEnd: r[1] * 0.985, dur: 0.22, gain: 0.025 * vol });
          this.tone({ type: 'sawtooth', freq: r[1] / 2, dur: 0.2, gain: 0.012 * vol });
        });
      }, this);
    });
    GA.register('wd_speakeasy_scratch', function (vol) {
      this.noise({ filter: 'bandpass', freq: 2400, freqEnd: 300, dur: 0.45, gain: 0.16 * vol });
      this.tone({ type: 'sawtooth', freq: 300, freqEnd: 80, dur: 0.4, gain: 0.05 * vol });
    });
    GA.register('wd_speakeasy_knock', function (vol) {
      [0, 180, 360, 760, 900].forEach(function (d) {
        this.later(d, function () {
          this.noise({ filter: 'lowpass', freq: 500, dur: 0.08, gain: 0.25 * vol });
          this.tone({ type: 'sine', freq: 140, freqEnd: 90, dur: 0.09, gain: 0.12 * vol });
        });
      }, this);
    });
    GA.register('wd_speakeasy_joe', function (vol) {
      // "Joe sent you?" -- a gruff voice through a hatch
      [[0, 150, 120, 0.22], [260, 170, 140, 0.2], [500, 140, 190, 0.34]].forEach(function (s) {
        this.later(s[0], function () {
          this.tone({ type: 'sawtooth', freq: s[1], freqEnd: s[2], dur: s[3], gain: 0.05 * vol });
          this.noise({ filter: 'bandpass', freq: 700, dur: s[3], gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('wd_speakeasy_shaker', function (vol) {
      for (var i = 0; i < 8; i++) {
        this.later(i * 110, function () { this.noise({ filter: 'highpass', freq: 3500, dur: 0.07, gain: 0.06 * vol }); });
      }
    });
    GA.register('wd_speakeasy_wheel', function (vol) {
      for (var i = 0; i < 12; i++) {
        this.later(i * 60 + i * i * 6, function () { this.tone({ type: 'square', freq: 2400, dur: 0.02, gain: 0.03 * vol }); });
      }
    });
    GA.register('wd_speakeasy_dice', function (vol) {
      [0, 90, 240].forEach(function (d) {
        this.later(d, function () { this.noise({ filter: 'bandpass', freq: 2200, dur: 0.05, gain: 0.12 * vol }); });
      }, this);
    });
    GA.register('wd_speakeasy_bubble', function (vol) {
      [0, 220, 380, 700].forEach(function (d, i) {
        this.later(d, function () { this.tone({ type: 'sine', freq: 180 + i * 40, freqEnd: 420 + i * 30, dur: 0.12, gain: 0.06 * vol }); });
      }, this);
    });
    GA.register('wd_speakeasy_tick', function (vol) {
      [0, 90, 180, 360].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'square', freq: 1800, dur: 0.015, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('wd_speakeasy_ring', function (vol) {
      [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13].forEach(function (i) {
        this.later(i * 55, function () { this.tone({ type: 'square', freq: i % 2 ? 640 : 800, dur: 0.05, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('wd_speakeasy_record', function (vol) {
      var tune = [523, 587, 659, 523, 659, 698, 784, 659, 587, 523];
      tune.forEach(function (f, i) {
        this.later(i * 300, function () { this.tone({ type: 'triangle', freq: f, dur: 0.3, gain: 0.03 * vol }); });
      }, this);
      this.noise({ filter: 'highpass', freq: 3000, dur: 3.0, gain: 0.015 * vol });
    });
    GA.register('wd_speakeasy_radio', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1400, dur: 1.2, gain: 0.03 * vol });
      [392, 440, 494, 440, 392].forEach(function (f, i) {
        this.later(200 + i * 240, function () { this.tone({ type: 'sine', freq: f, dur: 0.22, gain: 0.025 * vol }); });
      }, this);
    });
    GA.register('wd_speakeasy_hiss', function (vol) {
      this.noise({ filter: 'highpass', freq: 2500, freqEnd: 4000, dur: 0.9, gain: 0.08 * vol });
    });
    GA.register('wd_speakeasy_buzzer', function (vol) {
      for (var i = 0; i < 3; i++) {
        this.later(i * 420, function () { this.tone({ type: 'square', freq: 118, dur: 0.32, gain: 0.07 * vol }); });
      }
    });
    GA.register('wd_speakeasy_snore', function (vol) {
      this.noise({ filter: 'lowpass', freq: 220, freqEnd: 380, dur: 1.0, gain: 0.12 * vol });
      this.later(1200, function () { this.tone({ type: 'sine', freq: 900, freqEnd: 600, dur: 0.5, gain: 0.02 * vol }); });
    });
    GA.register('wd_speakeasy_squeak', function (vol) {
      [0, 140].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'sine', freq: 3200, freqEnd: 4200, dur: 0.07, gain: 0.03 * vol }); });
      }, this);
    });
    GA.register('wd_speakeasy_bell', function (vol) {
      [0, 360].forEach(function (d) {
        this.later(d, function () {
          this.tone({ type: 'sine', freq: 1568, dur: 0.7, gain: 0.06 * vol });
          this.tone({ type: 'sine', freq: 2349, dur: 0.5, gain: 0.025 * vol });
        });
      }, this);
    });
    GA.register('wd_speakeasy_rumble', function (vol) {
      this.noise({ filter: 'lowpass', freq: 260, dur: 3.5, gain: 0.12 * vol });
      for (var i = 0; i < 6; i++) {
        this.later(400 + i * 520, function () { this.noise({ filter: 'bandpass', freq: 900, dur: 0.06, gain: 0.05 * vol }); });
      }
    });
    GA.register('wd_speakeasy_el', function (vol) {
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 200, dur: 4.5, gain: 0.2 * vol });
      this.tone({ type: 'sawtooth', freq: 70, freqEnd: 55, dur: 4.0, gain: 0.04 * vol });
      for (var i = 0; i < 16; i++) {
        this.later(i * 240, function () { this.noise({ filter: 'bandpass', freq: 1500, dur: 0.05, gain: 0.07 * vol }); });
      }
    });
    GA.register('wd_speakeasy_gong', function (vol) {
      [0, 500, 1000].forEach(function (d) {
        this.later(d, function () {
          this.tone({ type: 'sine', freq: 420, dur: 0.6, gain: 0.08 * vol });
          this.tone({ type: 'sine', freq: 1130, dur: 0.4, gain: 0.03 * vol });
        });
      }, this);
    });
    GA.register('wd_speakeasy_meow', function (vol) {
      this.tone({ type: 'sawtooth', freq: 600, freqEnd: 900, dur: 0.25, gain: 0.03 * vol });
      this.later(250, function () { this.tone({ type: 'sawtooth', freq: 900, freqEnd: 420, dur: 0.45, gain: 0.03 * vol }); });
      this.noise({ filter: 'highpass', freq: 3000, dur: 0.6, gain: 0.03 * vol });
    });
    GA.register('wd_speakeasy_coo', function (vol) {
      [0, 420].forEach(function (d) {
        this.later(d, function () { this.tone({ type: 'sine', freq: 340, freqEnd: 260, dur: 0.35, gain: 0.04 * vol }); });
      }, this);
    });
  }

  // ======================================================= arrival scene
  var Intro = global.AreaIntro;
  if (Intro) {
    var K = Intro.kit;
    var VW = K.VW, VH = K.VH, seg = K.seg, lerp = K.lerp, outCubic = K.outCubic, outBack = K.outBack;
    var dot = K.dot, additive = K.additive, roundRect = K.roundRect, fitSize = K.fitSize;
    var between = K.between, rgba = K.rgba, wobble = K.wobble;
    var SERIF = 'Georgia, "Times New Roman", serif';

    // a blue parrot, side on, perched
    function parrot(ctx, x, y, s, col) {
      ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
      ctx.fillStyle = col;
      ctx.beginPath(); ctx.ellipse(0, 0, 26, 40, -0.35, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.arc(10, -42, 18, 0, TAU); ctx.fill();
      ctx.beginPath(); ctx.moveTo(-14, 26); ctx.lineTo(-40, 96); ctx.lineTo(-22, 98); ctx.lineTo(2, 34); ctx.fill();
      ctx.fillStyle = '#f2e8c8';
      ctx.beginPath(); ctx.moveTo(24, -48); ctx.quadraticCurveTo(44, -44, 34, -24); ctx.lineTo(24, -32); ctx.fill();
      ctx.fillStyle = '#1a1a1e'; ctx.beginPath(); ctx.arc(14, -46, 3.5, 0, TAU); ctx.fill();
      ctx.restore();
    }

    Intro.register('wd_speakeasy', {
      name: 'The Blue Parrot',
      tagline: 'Behind the barber shop, under Halsted Street: the best gin in Chicago, a seven-piece band -- and tonight, a body. Keep your voice down.',
      accent: '#4affe0',
      cues: [[0.2, 'wd_speakeasy_rumble', 0.4], [1.1, 'wd_speakeasy_knock', 0.9], [2.0, 'wd_speakeasy_joe', 0.8],
             [2.9, 'wd_speakeasy_jazz', 0.9], [4.7, 'wd_whistle', 0.35]],
      tagY: 262, tagAt: 4.1,
      setup: function (r) {
        var d = { rain: [], windows: [], dancers: [] };
        for (var i = 0; i < 140; i++) d.rain.push([between(r, 0, VW), between(r, 0, VH), between(r, 0.6, 1.4)]);
        for (var k = 0; k < 40; k++) d.windows.push([between(r, 0, VW), between(r, 40, 300), r() < 0.6]);
        for (var j = 0; j < 4; j++) d.dancers.push(between(r, 0, 6));
        return d;
      },
      draw: function (ctx, t, d) {
        // the city behind, the rain, a lamp's halo
        var g = ctx.createLinearGradient(0, 0, 0, VH);
        g.addColorStop(0, '#05070e'); g.addColorStop(0.6, '#1a1e34'); g.addColorStop(1, '#2a2430');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
        ctx.fillStyle = '#0c0e18';
        for (var b = 0; b < 9; b++) ctx.fillRect(b * 190 - 20, 120 + (b * 73) % 140, 170, 600);
        d.windows.forEach(function (w) {
          ctx.fillStyle = w[2] ? rgba('#ffd88a', 0.55) : '#14161e';
          ctx.fillRect(w[0], w[1] + 120, 12, 16);
        });
        // the shop front: brick, the barber's window, the door with its hatch
        var zoom = 1 + seg(t, 2.6, 4.2) * 0.35;
        ctx.save();
        ctx.translate(800, 470); ctx.scale(zoom, zoom); ctx.translate(-800, -520);
        ctx.fillStyle = '#5a2a20'; ctx.fillRect(260, 140, 1080, 760);
        ctx.strokeStyle = 'rgba(30,10,8,0.5)'; ctx.lineWidth = 2;
        for (var row = 0; row < 38; row++) {
          ctx.beginPath(); ctx.moveTo(260, 140 + row * 20); ctx.lineTo(1340, 140 + row * 20); ctx.stroke();
        }
        // the window, lit, gold letters on it, the chairs behind
        ctx.fillStyle = '#ffe2a0'; ctx.fillRect(820, 380, 420, 300);
        ctx.fillStyle = 'rgba(40,30,20,0.55)';
        for (var c = 0; c < 3; c++) { ctx.fillRect(860 + c * 130, 560, 70, 90); ctx.fillRect(870 + c * 130, 500, 50, 70); }
        ctx.fillStyle = '#c8962a'; ctx.font = 'bold 38px ' + SERIF; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillText("SAL'S", 1030, 430); ctx.font = 'bold 30px ' + SERIF; ctx.fillText('BARBER SHOP', 1030, 474);
        ctx.strokeStyle = '#2a1a14'; ctx.lineWidth = 12; ctx.strokeRect(820, 380, 420, 300);
        // the pole, its stripes going round
        ctx.save();
        ctx.beginPath(); roundRect(ctx, 744, 360, 40, 220, 18); ctx.clip();
        ctx.fillStyle = '#f2f2f2'; ctx.fillRect(744, 360, 40, 220);
        for (var s = -4; s < 14; s++) {
          var yy = 360 + s * 24 + (t * 60) % 48;
          ctx.fillStyle = s % 2 ? '#c8202a' : '#1e3a8a';
          ctx.beginPath(); ctx.moveTo(744, yy); ctx.lineTo(784, yy - 20); ctx.lineTo(784, yy - 8); ctx.lineTo(744, yy + 12); ctx.fill();
        }
        ctx.restore();
        ctx.fillStyle = '#c8ccd4'; ctx.fillRect(738, 346, 52, 16); ctx.fillRect(738, 578, 52, 16);
        // the door: shut, then its hatch, then wide open on the club
        var open = outCubic(seg(t, 2.7, 3.4));
        ctx.fillStyle = '#ffcf70'; ctx.fillRect(420, 360, 260, 520);
        if (open > 0) {
          additive(ctx, function () { dot(ctx, '#ffb84a', 550, 640, 360 * open, 0.35 * open); });
          ctx.fillStyle = 'rgba(30,20,30,0.85)';
          d.dancers.forEach(function (ph, i) {
            var x = 460 + i * 56, kick = Math.sin(t * 9 + ph) * 18;
            ctx.beginPath(); ctx.arc(x, 600, 12, 0, TAU); ctx.fill();
            ctx.fillRect(x - 12, 612, 24, 60);
            ctx.save(); ctx.translate(x, 670); ctx.rotate(kick / 40); ctx.fillRect(-6, 0, 12, 50); ctx.restore();
            ctx.save(); ctx.translate(x, 670); ctx.rotate(-kick / 40); ctx.fillRect(-6, 0, 12, 50); ctx.restore();
          });
        }
        ctx.save();
        ctx.translate(420, 360); ctx.scale(1 - open * 0.85, 1);
        ctx.fillStyle = '#3a1e14'; ctx.fillRect(0, 0, 260, 520);
        ctx.strokeStyle = '#1e0e08'; ctx.lineWidth = 6; ctx.strokeRect(24, 30, 212, 200); ctx.strokeRect(24, 270, 212, 220);
        var hatch = seg(t, 1.6, 1.8) * (1 - seg(t, 2.5, 2.6));
        ctx.fillStyle = '#1a1a1e'; ctx.fillRect(80, 110, 100, 40);
        if (hatch > 0) {
          ctx.fillStyle = '#ffd89a'; ctx.fillRect(80, 110, 100 * hatch, 40);
          var look = Math.sin((t - 1.7) * 5) * 10;
          ctx.fillStyle = '#f2f0ea'; ctx.fillRect(96, 120, 24, 18); ctx.fillRect(140, 120, 24, 18);
          ctx.fillStyle = '#1a1a1e'; ctx.fillRect(104 + look, 122, 10, 14); ctx.fillRect(148 + look, 122, 10, 14);
        }
        ctx.fillStyle = '#5a3a20'; ctx.fillRect(80 + 100 * hatch, 110, 100 - 100 * hatch, 40);
        ctx.restore();
        ctx.strokeStyle = '#1e0e08'; ctx.lineWidth = 14; ctx.strokeRect(420, 360, 260, 520);
        // the wet pavement, the light on it
        ctx.fillStyle = '#1a1c24'; ctx.fillRect(0, 880, VW, 40);
        ctx.fillStyle = rgba('#ffcf70', 0.25 + 0.3 * open); ctx.fillRect(420, 880, 260, 40);
        ctx.restore();
        // the rain over all of it
        ctx.strokeStyle = 'rgba(190,210,240,0.45)'; ctx.lineWidth = 2;
        d.rain.forEach(function (rr) {
          var y = (rr[1] + t * 900 * rr[2]) % VH, x = (rr[0] + t * 120) % VW;
          ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 6, y + 26 * rr[2]); ctx.stroke();
        });
      },
      title: function (ctx, t, d, run) {
        // the title on a matchbook from the club, flipped open
        var at = 3.3, into = seg(t, at, at + 0.6);
        if (into <= 0) return;
        var k = outBack(into, 1.3);
        ctx.save();
        ctx.translate(800, 640 + (1 - k) * 420);
        ctx.rotate(0.04 + wobble(t, at + 0.6, 0.03, 8, 3));
        ctx.globalAlpha = run.alpha;
        ctx.fillStyle = '#124848'; roundRect(ctx, -470, -120, 940, 240, 14); ctx.fill();
        ctx.strokeStyle = '#d8a838'; ctx.lineWidth = 6; roundRect(ctx, -452, -102, 904, 204, 10); ctx.stroke();
        for (var m = 0; m < 14; m++) {
          ctx.fillStyle = '#efe4c8'; ctx.fillRect(-440 + m * 26, -176, 16, 60);
          ctx.fillStyle = '#c8202a'; ctx.beginPath(); ctx.ellipse(-432 + m * 26, -180, 10, 14, 0, 0, TAU); ctx.fill();
        }
        parrot(ctx, -360, 10, 0.95, '#4affe0');
        var name = (run.info.name || 'The Blue Parrot').toUpperCase();
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        var size = fitSize(ctx, name, 'bold #px ' + SERIF, 78, 640, 0.04);
        ctx.font = 'bold ' + size + 'px ' + SERIF;
        ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillText(name, 63, -7);
        ctx.fillStyle = '#4affe0'; ctx.fillText(name, 60, -10);
        ctx.font = 'italic 22px ' + SERIF; ctx.fillStyle = '#d8a838';
        ctx.fillText('Members only  ~  Say Joe sent you  ~  Halsted St.', 60, 62);
        ctx.restore();
      }
    });
  }

  // ========================================================= the picture
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    var KNIFE = { data: { parts: [
      { t: 'box', p: [0, 0, -0.1], s: [0.22, 0.28, 0.7], c: '#2a1a12' },
      { t: 'box', p: [0, 0, 0.32], s: [0.5, 0.16, 0.14], c: '#c8a040', m: 'metal' },
      { t: 'wedge', p: [0, 0.04, 1.02], s: [0.08, 0.36, 1.3], c: '#d8dce4', m: 'metal' }] } };
    var TORCH = { data: { parts: [
      { t: 'cyl', p: [0, 0, 0.3], s: [0.4, 1.4, 0.4], c: '#2a2a30', m: 'metal', r: [Math.PI / 2, 0, 0] },
      { t: 'cyl', p: [0, 0, 1.05], s: [0.6, 0.3, 0.6], c: '#fff4c0', m: 'neon', r: [Math.PI / 2, 0, 0] }] } };
    function fedoraWear(c) {
      return [{ t: 'cyl', p: [0, 5.85, 0], s: [2.6, 0.14, 2.6], c: c },
              { t: 'box', p: [0, 6.35, 0], s: [1.6, 0.9, 1.6], c: c },
              { t: 'box', p: [0, 6.02, 0], s: [1.64, 0.2, 1.64], c: '#1a1a1e' }];
    }
    /* The Blue Parrot from the foot of the bandstand: the dance floor, the
       mirror ball, the bar glowing behind; a body on the boards; the cops
       coming in with their flashlights, the killer slipping off with the
       knife, Lulu Belle frozen at her microphone. */
    Thumbs.registerWorld('wd_speakeasy', {
      sky: { top: '#06080f', horizon: '#1e2236', sun: [0.3, 0.5, -0.4], clouds: 0, tint: '#ffd8a8' },
      camera: [[15, 15, 25], [-5, 3.5, -5], 50],
      build: function (parts, k) {
        // the club's floor, its walls, the beams overhead
        k.box([0, -0.5, 0], [60, 1.0, 50], '#3a2a24', { dec: 'planks', dw: 1 });
        k.box([0, 9, -17], [52, 18, 1], '#1e4a4e');
        k.box([-25, 9, 2], [1, 18, 38], '#1e4a4e');
        k.box([-1, 0.03, -1], [18, 0.06, 14], '#f2efe6', { dec: 'speakeasy_checker', dw: 1 });
        // the bandstand in the corner: the curtain, the gold arch, the piano,
        // Lulu Belle at her microphone with her hands up
        k.box([-18.5, 0.7, -9], [12, 1.4, 15], '#3a1a14');
        k.box([-24.3, 8, -9], [0.3, 13, 13], '#8a1a24', { dec: 'speakeasy_curtain' });
        k.box([-12.6, 7.5, -16.2], [0.9, 13, 0.9], '#d8a838', { m: 'metal' });
        k.box([-12.6, 7.5, -1.8], [0.9, 13, 0.9], '#d8a838', { m: 'metal' });
        k.box([-12.6, 14.4, -9], [1.0, 1.6, 15.4], '#d8a838', { m: 'metal' });
        k.box([-22.4, 3.8, -13.5], [2.4, 4.8, 5.0], '#1a1a1e');
        k.shape('cyl', [-13.6, 3.8, -6], [0.2, 4.8, 0.2], '#d8dce4', { m: 'metal' });
        k.box([-13.6, 6.4, -6], [0.5, 0.7, 0.5], '#d8dce4', { m: 'metal' });
        k.player(-15, -6, 1.57, { y: 1.4, anim: 'idle', time: 0.1, holding: null, pitch: 0.1,
                                  wear: [{ t: 'box', p: [0, 5.6, -0.1], s: [2.3, 1.0, 2.2], c: '#1a1a1e' },
                                         { t: 'box', p: [0.8, 6.6, -0.3], s: [0.2, 1.6, 0.5], c: '#f2f0ea' },
                                         { t: 'box', p: [0, 2.6, 0], s: [2.4, 1.6, 1.4], c: '#c83a6a' }] });
        // the bar along the back: counter, stools, the shelves of bottles,
        // the mirror, and the parrot in teal neon over it all
        k.box([6, 1.8, -12.5], [24, 3.6, 2], '#5a2a1a');
        k.box([6, 3.7, -12.5], [24.4, 0.25, 2.3], '#2a1a14');
        for (var g = 0; g < 7; g++) k.box([-5 + g * 3.6, 1.8, -11.46], [0.2, 3.2, 0.04], '#d8a838', { m: 'metal' });
        for (var sb = 0; sb < 6; sb++) {
          k.shape('cyl', [-3 + sb * 3.6, 1.2, -9.8], [1.0, 2.4, 1.0], '#d8dce4', { m: 'metal' });
          k.shape('cyl', [-3 + sb * 3.6, 2.5, -9.8], [1.4, 0.3, 1.4], '#8a1a24');
        }
        for (var row = 0; row < 3; row++) {
          k.box([6, 1.0 + row * 2.6, -15.8], [24, 0.25, 1.2], '#5a2a1a');
          for (var b = 0; b < 26; b++) {
            var h = 1.0 + ((b * 7 + row * 3) % 5) * 0.15;
            k.shape('cyl', [-5.5 + b * 0.92, 1.12 + row * 2.6 + h / 2, -15.8], [0.5, h, 0.5],
                    ['#2a5a2a', '#6a3a1a', '#c8a050', '#8a2a2a', '#3a2a5a', '#d8e0e0'][(b + row) % 6], { m: 'glass', a: 0.85 });
          }
        }
        k.box([6, 9.6, -16.4], [22, 2.4, 0.1], '#c8d8e0', { dec: 'speakeasy_mirror' });
        var NEON = '#4affe0';
        [[0, 13.2, 1.6, 2.4], [1.1, 14.8, 1.2, 1.2], [-1.0, 11.6, 0.5, 2.6], [1.9, 14.9, 0.8, 0.35]].forEach(function (q, i) {
          k.box([6 + q[0], q[1], -16.3], [q[2], q[3], 0.2], i === 3 ? '#ffd27a' : NEON, { m: 'neon' });
        });
        k.box([6, 13.4, -16.45], [7, 5.6, 0.1], '#124848');
        // the mirror ball on its chain, its flecks of light on the floor
        k.shape('cyl', [-1, 16, -1], [0.12, 6, 0.12], '#c8ccd4', { m: 'metal' });
        k.shape('sph', [-1, 12.4, -1], [2.8, 2.8, 2.8], '#e8eef2', { dec: 'mirror', m: 'metal' });
        for (var f = 0; f < 22; f++) {
          var a = f * 2.4, r = 2.5 + (f * 37 % 9);
          k.box([-1 + Math.cos(a) * r, 0.08, -1 + Math.sin(a) * r * 0.7], [0.6, 0.04, 0.6],
                ['#ffffff', '#ff9ad8', '#9affe8'][f % 3], { m: 'neon', a: 0.7 });
        }
        // two tables, their candles; a chair knocked over
        [[10, 8], [-10, 10]].forEach(function (tb) {
          k.shape('cyl', [tb[0], 1.4, tb[1]], [0.5, 2.8, 0.5], '#1a1a1e');
          k.shape('cyl', [tb[0], 2.95, tb[1]], [2.6, 0.3, 2.6], '#f2f0ea');
          k.shape('cone', [tb[0], 3.5, tb[1]], [0.3, 0.7, 0.3], '#ffb84a', { m: 'neon' });
          k.shape('sph', [tb[0], 3.5, tb[1]], [1.6, 1.6, 1.6], '#ffb84a', { m: 'neon', a: 0.18 });
        });
        k.shape('cyl', [3, 0.7, 6], [1.3, 1.8, 1.3], '#8a1a24', { r: [1.4, 0, 0.3] });
        // the body on the dance floor, chalked, his hat beside him
        k.attach(1, 0.08, 1.5, 0.9, [
          { t: 'box', p: [0, 0.5, 0], s: [2.0, 1.0, 2.6], c: '#3a3a44' },
          { t: 'box', p: [0, 0.58, 2.1], s: [1.2, 1.1, 1.2], c: '#f5cd30' },
          { t: 'box', p: [1.45, 0.4, 0.4], s: [0.9, 0.8, 2.4], c: '#3a3a44' },
          { t: 'box', p: [-1.45, 0.4, 0.2], s: [0.9, 0.8, 2.4], c: '#3a3a44' },
          { t: 'box', p: [0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#3a3a44' },
          { t: 'box', p: [-0.55, 0.42, -2.55], s: [0.95, 0.85, 2.6], c: '#3a3a44' },
          { t: 'cyl', p: [2.4, 0.2, 3.4], s: [2.2, 0.14, 2.2], c: '#2a2a30' },
          { t: 'box', p: [2.4, 0.5, 3.4], s: [1.3, 0.6, 1.3], c: '#2a2a30' },
          { t: 'box', p: [0, 0.04, 3.1], s: [3.4, 0.04, 0.18], c: '#f2f0ea' },
          { t: 'box', p: [0, 0.04, -4.1], s: [2.8, 0.04, 0.18], c: '#f2f0ea' },
          { t: 'box', p: [2.05, 0.04, -0.5], s: [0.18, 0.04, 7.2], c: '#f2f0ea' },
          { t: 'box', p: [-2.05, 0.04, -0.5], s: [0.18, 0.04, 7.2], c: '#f2f0ea' },
          { t: 'cyl', p: [0.8, 0.03, 1.2], s: [2.4, 0.04, 1.8], c: '#6a0a12' }]);
        // the cops coming in, a flashlight's beam on the killer
        k.player(16, 2, -1.75, { anim: 'walk', time: 0.4, holding: TORCH,
                                wear: [{ t: 'cyl', p: [0, 5.85, 0], s: [2.0, 0.2, 2.0], c: '#1a2238' },
                                       { t: 'cyl', p: [0, 6.3, 0], s: [1.6, 0.8, 1.6], c: '#1e2a4a' },
                                       { t: 'box', p: [0, 6.3, 0.82], s: [0.3, 0.3, 0.06], c: '#d8b040', m: 'metal' }] });
        k.shape('cone', [6.5, 3.6, -2.2], [5.0, 18, 5.0], '#fff4c0', { m: 'neon', a: 0.13, r: [0, 0, -1.42] });
        k.shape('cyl', [-3.5, 0.1, -4], [6, 0.04, 4.4], '#fff4c0', { m: 'neon', a: 0.28 });
        k.player(-3.5, -4, 2.6, { anim: 'run', time: 0.3, holding: KNIFE, face: 'face_angry', wear: fedoraWear('#2a2a30') });
        k.player(-8, 4, 0.9, { anim: 'idle', time: 0.6, holding: null,
                               wear: [{ t: 'box', p: [0, 5.6, -0.1], s: [2.3, 1.0, 2.2], c: '#1a1a1e' },
                                      { t: 'box', p: [0.6, 6.4, -0.2], s: [0.2, 1.2, 0.4], c: '#4affe0' }] });
      }
    });
  }
})(window);
