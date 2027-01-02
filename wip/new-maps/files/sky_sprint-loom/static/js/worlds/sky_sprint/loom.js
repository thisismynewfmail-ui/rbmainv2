/* The Great Loom (app/game/maps/events/sky_sprint/loom.py): the browser's half
   of its machines (app/game/worlds/area_rules/sky_sprint/loom.py -- keep the
   two in step), how the stock ones look here, its moving scenery, its sounds.

   Machines of its own:
     loom_belt       the drums in the spool yard, the cloth with its pattern
                     running off the loom, the seam being sewn
     loom_heddles    ten harps on the castle's cords, dipping in a wave
     loom_beater     the comb with three doors in it
     loom_yarn       the kitten's balls of yarn; in double time, gold shuttles
     loom_skein      wet skeins swinging
     loom_needle     the sewing machine's needle, set to zig-zag
     loom_stab       the embroiderer's needle through the tapestry
     loom_dip        the vats: fall in and you leave coloured footprints
     loom_cards      the floor of punched cards, and the light through them
   Looks for the stock ones:
     loom_tread (the wheel's treads), loom_ball (balls of yarn afloat),
     loom_steam (the kettle's lid), loom_shuttle, loom_button, loom_strip

   Scenery that people will remember, it is hoped:
     loom_grip       the Weaver's two hands, throwing the shuttle across
     loom_kitten     as big as a church, and after the wool
     loom_dawn       the finished cloth going out to the sun, with everybody
                     who has crossed it woven in
     loom_sun        which comes up as the race goes on
     loom_hum        the warp: run on it and it plays
     loom_treadles   what is under the loom: two feet, in socks
     loom_mice       and who works nights */
(function (global) {
  'use strict';
  var TAU = Math.PI * 2, PI = Math.PI, H = Math.PI / 2;
  var Rigs = global.Rigs, SM = global.SkyMachines, GA = global.GameAudio;
  var LINEN = '#f6ead0', LINEN_D = '#e2cda2', WALNUT = '#8a5230', WALNUT_D = '#5e3520', WALNUT_L = '#a9693c';
  var BEECH = '#dda55f', BEECH_L = '#eebf7c', BRASS = '#eabc42', BRASS_D = '#b98a28', IRON = '#4a4a58', STEEL = '#ccd4e0';
  var MADDER = '#e0322c', MADDER_D = '#a81f22', INDIGO = '#2f49c4', INDIGO_D = '#1f2f8a', WELD = '#ffd22e';
  var SAFFRON = '#ffa826', ROSE = '#ff5f86', VIOLET = '#8a48c0', TEAL = '#1fb5a6', LEAF = '#4fc24a', LEAF_D = '#2f8f3c';
  var RED = '#ff2a2a', WOOL = '#fff3e4', INK = '#2a2028', GOLD = '#ffd75a', HAND = '#ecd9b4', HAND_D = '#d6bd92';
  // the morning, from the middle of the cloth out
  var DAWN = ['#fff2b4', '#ffd84a', '#ffb62e', '#ff9238', '#ff6e50', '#f54c6c', '#cc3c8c', '#9440ae', '#5c4ac8', '#3450c0'];
  function dawn(u) { return DAWN[Math.max(0, Math.min(DAWN.length - 1, Math.floor(Math.abs(u) * DAWN.length)))]; }

  // ============================================================= painters
  /* The tapestry's pictures: each of these sixteen by sixteen is a course the
     race is also run on, a letter a stitch. */
  var PICTURES = {
    dragonroost: ['oooooooooooooooo', 'ooooooooyyoooooo', 'ooooooogggyoooro', 'oooooogkggggorro', 'oooooogggggrrroo', 'ooggoooogggooooo',
                  'ogggooogggoooooo', 'ggogggggggoooooo', 'goooggggggoooooo', 'oooooggggggoobbo', 'oobboogooogobbbb', 'obbbbgoooogbbbbb',
                  'bbbbbbbbbbbbbbbb', 'bbbbdbbbbbbdbbbb', 'bbbdddbbbbdddbbb', 'bbbbbbbbbbbbbbbb'],
    musicbox: ['vvvvvvvvvvvvvvvv', 'vvvvvvvwwvvvvvvv', 'vvvvvvvwwvvvvyvv', 'vvyvvvpppvvvvyvv', 'vvyyvpppppvvvyyv', 'vyyvvvvwvvvvyyvv',
               'vyyvvvvwvvvvyyvv', 'vvvvvvvwvvvvvvvv', 'vvvvvyyyyyvvvvvv', 'vvrrrrrrrrrrrrvv', 'vvryyrryyrryyrvv', 'vvryyrryyrryyrvv',
               'vvrrrrrrrrrrrrvv', 'vvyyyyyyyyyyyyvv', 'vvyvvvvvvvvvvyvv', 'vvvvvvvvvvvvvvvv'],
    honeycomb: ['cccccccccccccccc', 'cccooooccoooocce', 'ccoyyyyooyyyyocc', 'coyyyyyyyyyyyyoc', 'coyyyyoooyyyyyoc', 'cooyyoyyyoyyoocc',
                'coyooyyyyyooyyoc', 'oyyyoyyyyyoyyyyo', 'oyyyoyykyyoyyyyo', 'oyyyyokykoyyyyyo', 'cooooyykyyooooce', 'cccoyyyyyyoccwwc',
                'ccccoyyyyoccwkyk', 'cgcccoooocccckyk', 'gggcgcccgccgcggc', 'gggggggggggggggg'],
    pinball: ['nnnnnnnnnnnnnnnn', 'nrrrrrrrrrrrrrrn', 'nrnnnnnnnnnnnnrn', 'nrnnyynnnnppnnrn', 'nrnyyyynnppppnrn', 'nrnyyyynnppppnrn',
              'nrnnyynnnnppnnrn', 'nrnnnnntttnnnnrn', 'nrnnnnttttnnnnrn', 'nrnnnnnttnnnwnrn', 'nrnnnnnnnnnwwnrn', 'nrnwnnnnnnnnnnrn',
              'nrnwwwnnnnwwwnrn', 'nrnnnwwnnwwnnnrn', 'nrrrrrrrrrrrrrrn', 'nnnnnnnnnnnnnnnn'],
    airships: ['cccccccccccccccc', 'cccccwwwwwwccccc', 'cccwwrrrrrrwwccc', 'ccwrrrrrrrrrrwcc', 'cwwwwwwwwwwwwwwc', 'crrrrrrrrrrrrrrc',
               'ccwwwwwwwwwwwwcc', 'cccwwrrrrrrwwccc', 'cccccncccncccccc', 'cccccncccncccccc', 'ccckkkkkkkkkcccc', 'ccckykykykykcccc',
               'cccckkkkkkkccwwc', 'cwwccccccccwwwww', 'wwwwcccwwwwwwwww', 'wwwwwwwwwwwwwwww'],
    moonbase: ['nnnnnnnnnnnnnnnn', 'nwnnnnnncbbcnnnn', 'nnnnnwncbggbcnnn', 'nnnnnnncbbgbcnnw', 'nnnnnnnncbbcnnnn', 'nnnwnnnnnnnnnnnn',
               'nnnnnnnnnnnwnnnn', 'nwnnnrnnnnnnnnnn', 'nnnnrwrnnnnnwnnn', 'nnnnwwwnnnnnnnnn', 'nnnnwcwnnnwwwnnn', 'nnnrwwwrnwcccwnn',
               'eeeeeeeeeeeeeeee', 'eeddeeeeeedddeee', 'eeeeeeeddeeeeeee', 'eeeeeeeeeeeeeeee'],
    icepalace: ['nnnnnnntnnnnnnnn', 'nnttttnttttttnnn', 'nttnnttgnnngttgn', 'ngnnnngnnnnngnnn', 'nnnnnnncnnnnnnnn', 'nnnnnnccwnnnnnnn',
                'nncnnncwwnnnncnn', 'nccnnccwwwnnccwn', 'nccnnccwwwnnccwn', 'cccwnccwwwnccwww', 'cccwnccwwwnccwww', 'ccwwcccwwwwccwww',
                'ccwwccbbbwwccwww', 'ccwwccbbbwwccwww', 'cccccccccccccccc', 'wwwwwwwwwwwwwwww'],
    spookspire: ['vvvvvvvvvvvvvvvv', 'vvyyyvvvvkvvvvvv', 'vyyyyyvvkkkvvvvv', 'vyyyyyvvkkkvvwvv', 'vvyyyvvkkkkkwwwv', 'vvvvvvvkykykwkkw',
                 'vvkvvvvkkkkkwwww', 'vkkkvkvkkkkkwwww', 'vvvvvvvkykykwvwv', 'vvvvvvvkkkkkvvvv', 'vvvvvvkkkkkkkvvv', 'vvoovvkykkkykvvv',
                 'voyyovkkkkkkkvvv', 'vooookkkykykkkvv', 'ggggggkkkkkkkggg', 'gggggggggggggggg'],
    candy: ['pppppppppppppppp', 'pwwppppppppppwwp', 'wwwwpprrrpppwwww', 'pppprrwwwrrppppp', 'ppprrwrrrwrrpppp', 'ppprwrrwrrwrpppp',
            'ppprwrwwwrwrpppp', 'ppprrwrrrwrrpppp', 'pppprrwwwrrppppp', 'pppppprrrppppppp', 'pppppppwppppgppp', 'ppyppppwpppggpgp',
            'pyyypppwppgggggg', 'yyyyyppwpggggggg', 'kkkkkkkkkkkkkkkk', 'kkkkkkkkkkkkkkkk'],
    beanstalk: ['cccccccccccccccc', 'ccccceeecccccccc', 'cccceekeeccccccc', 'ccceeeeeeeeccwwc', 'wwwwwwwwwwwwwwww', 'cwwwwwwggwwwwwcc',
                'cccccccgcccccccc', 'cccgggggcccccccc', 'cccggccggggccccc', 'ccccccggcggccccc', 'cccccggccccccccc', 'cccggggccccccccc',
                'cccgcggccccrrccc', 'cccccgggcccwwccc', 'gggggggggggwwggg', 'gggggggggggggggg'],
    gamenight: ['rrrrrrrrrrrrrrrr', 'rwwwwwwrrrrrrrrr', 'rwkwwkwrrryyrrrr', 'rwwwwwwrryyyyrrr', 'rwwkkwwrrryyrrrr', 'rwwwwwwrryyyyrrr',
                'rwkwwkwrryyyyrrr', 'rwwwwwwryyyyyyrr', 'rrrrrrrrrrrrrrrr', 'wkwkwkwkwkwkwkwk', 'kwkwkwkwkwkwkwkw', 'wkwkwkwkwkwkwkwk',
                'kwkwkwkwkwkwkwkw', 'wkwkwkwkwkwkwkwk', 'dddddddddddddddd', 'dddddddddddddddd'],
    suntemple: ['oooooooyyooooooo', 'ooyooooyyooooyoo', 'oooyooyyyyooyooo', 'ooooooyyyyoooooo', 'yyyoooyyyyoooyyy', 'oooooooyyooooooo',
                'oooyoooddooooyoo', 'ooyoooddddooooyo', 'oooooddkkddooooo', 'ooooodddkkdooooo', 'oooodddddddddooo', 'ooodddkddkddddoo',
                'oodddddddddddddo', 'gdddddkddkddddgg', 'ggdddddkkddddddg', 'gggggggggggggggg'],
    weatherworks: ['cccccccccccccccc', 'cwwwccccccyyyccc', 'wwwwwwcccyyyyycc', 'cwwwwwccyyyyyyyc', 'cceeeeecyyyyyyyc', 'ceeeeeeeyyyyyyyc',
                   'eeeeeeeeeyyyyycc', 'eeeeeeeeecyyyccc', 'cbccbccbcccccccc', 'ccbccbccrrrrrccc', 'cbccbccroooooRcc', 'cccbccroyyyyyorc',
                   'ccccccroyggggyor', 'cccccroygbbbbgyo', 'wwwwwroygbwwbgyo', 'wwwwwwwwwwwwwwww'],
    snowball: ['bbbbbbbbbbbbbbbb', 'bbbbbbbbbbbbybbb', 'bbbbbbwbbbbbbbbb', 'bbbbbwwwbbbbbbbb', 'bbbbwwwwwbbbbbbb', 'bbbwwwcwwwbbwbbb',
               'bbwwwccwwwwwwwbb', 'bwwwccwwwwccwwwb', 'wwwwwwwwwwwwwwww', 'wgwwwwwwwwwwwwww', 'gggwwwwwwwweewww', 'wgwwwwwwwweeeeww',
               'wwwgwwwwwweeeeww', 'wwgggwwwwwweewww', 'wwwgwwwwwwwwwwww', 'wwwwwwwwwwwwwwww'],
    loom: ['oooooooooooooooo', 'ooooooooyooooooo', 'oooyooooyooooyoo', 'ooooyoooooooyooo', 'ooooooyyyyoooooo', 'yyyooyyyyyyooyyy',
           'oooooyyyyyyooooo', 'pppppppppppppppp', 'vvvvvvvvvvvvvvvv', 'llllllllllllllll', 'llllllllllllllll', 'llllllllrlllllll',
           'lllllllllrllllll', 'llllllllllssssll', 'llllllllllllllll', 'llllllllllllllll']
  };
  var STITCH = { o: '#ff9a3c', y: '#ffd93a', g: '#4fc24a', k: '#2a2028', r: '#e8322c', b: '#3f6ae8', d: '#b07a3c', v: '#6a3aa8',
                 w: '#fffaf0', p: '#ff8ab0', c: '#9adcff', n: '#1c2456', t: '#2ad8b4', e: '#c4ccd8', l: '#f6ead0', s: '#ccd4e0', R: '#e8322c' };
  var T = global.Textures;
  if (T && T.registerPainter) {
    var CELL = 128;
    Object.keys(PICTURES).forEach(function (name) {
      T.registerPainter('loom_x_' + name, function (ctx) {
        var rows = PICTURES[name], n = 16, s = CELL / n;
        for (var y = 0; y < n; y++) {
          for (var x = 0; x < n; x++) {
            var c = STITCH[(rows[y] || '')[x]] || '#f6ead0';
            ctx.fillStyle = c;
            ctx.fillRect(x * s, y * s, s, s);
            // the cross of the stitch: one thread over the other
            ctx.strokeStyle = 'rgba(0,0,0,0.20)'; ctx.lineWidth = 1.4;
            ctx.beginPath(); ctx.moveTo(x * s + 1, y * s + 1); ctx.lineTo(x * s + s - 1, y * s + s - 1); ctx.stroke();
            ctx.strokeStyle = 'rgba(255,255,255,0.34)'; ctx.lineWidth = 1.6;
            ctx.beginPath(); ctx.moveTo(x * s + s - 1, y * s + 1); ctx.lineTo(x * s + 1, y * s + s - 1); ctx.stroke();
          }
        }
      });
    });
    // gold work on black iron: scrolls either side of a flower
    T.registerPainter('loom_filigree', function (ctx) {
      ctx.fillStyle = '#26222e'; ctx.fillRect(0, 0, CELL, CELL);
      ctx.strokeStyle = '#eabc42'; ctx.lineWidth = 3; ctx.strokeRect(6, 6, 116, 116);
      ctx.lineWidth = 1.2; ctx.strokeRect(11, 11, 106, 106);
      ctx.lineCap = 'round';
      for (var q = 0; q < 4; q++) {
        ctx.save(); ctx.translate(64, 64); ctx.scale(q % 2 ? -1 : 1, q > 1 ? -1 : 1);
        ctx.lineWidth = 3.4; ctx.strokeStyle = '#eabc42';
        ctx.beginPath(); ctx.moveTo(6, 10); ctx.bezierCurveTo(16, 40, 46, 44, 46, 26); ctx.bezierCurveTo(46, 14, 30, 14, 32, 25); ctx.stroke();
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(20, 34); ctx.quadraticCurveTo(24, 50, 40, 48); ctx.stroke();
        ctx.fillStyle = '#ffe08a';
        ctx.beginPath(); ctx.ellipse(42, 45, 6, 3, -0.5, 0, TAU); ctx.fill();
        ctx.beginPath(); ctx.ellipse(12, 30, 5, 2.6, 0.9, 0, TAU); ctx.fill();
        ctx.restore();
      }
      for (var k = 0; k < 6; k++) {
        ctx.fillStyle = k % 2 ? '#ff5f86' : '#e0322c';
        ctx.beginPath(); ctx.ellipse(64 + Math.cos(k / 6 * TAU) * 8, 64 + Math.sin(k / 6 * TAU) * 8, 7, 5, k / 6 * TAU, 0, TAU); ctx.fill();
      }
      ctx.fillStyle = '#ffd22e'; ctx.beginPath(); ctx.arc(64, 64, 5, 0, TAU); ctx.fill();
    });
    // its maker's name
    T.registerPainter('loom_nipper', function (ctx) {
      ctx.fillStyle = '#26222e'; ctx.fillRect(0, 0, CELL, CELL);
      ctx.strokeStyle = '#eabc42'; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.ellipse(64, 60, 56, 40, 0, 0, TAU); ctx.stroke();
      ctx.lineWidth = 1.5; ctx.beginPath(); ctx.ellipse(64, 60, 50, 34, 0, 0, TAU); ctx.stroke();
      ctx.fillStyle = '#ffe08a'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = 'italic bold 27px Georgia, serif'; ctx.fillText('Nipper', 64, 56);
      ctx.font = 'bold 10px Verdana, sans-serif'; ctx.fillText('No. 9  ZIG-ZAG', 64, 78);
      ctx.fillText('MIND YOUR FINGERS', 64, 114);
    });
    // knitting: rows of Vs, printed over whatever colour is under it
    T.registerPainter('loom_knit', function (ctx) {
      ctx.lineCap = 'round';
      for (var y = -4; y < CELL + 8; y += 16) {
        for (var x = 0; x < CELL; x += 16) {
          ctx.strokeStyle = 'rgba(0,0,0,0.20)'; ctx.lineWidth = 6;
          ctx.beginPath(); ctx.moveTo(x + 2, y); ctx.lineTo(x + 8, y + 12); ctx.lineTo(x + 14, y); ctx.stroke();
          ctx.strokeStyle = 'rgba(255,255,255,0.30)'; ctx.lineWidth = 2.4;
          ctx.beginPath(); ctx.moveTo(x + 3, y - 1); ctx.lineTo(x + 8, y + 9); ctx.lineTo(x + 13, y - 1); ctx.stroke();
        }
      }
    });
    // a tabby's coat: broken stripes round the barrel of it
    T.registerPainter('loom_tabby', function (ctx) {
      ctx.lineCap = 'round';
      for (var k = 0; k < 7; k++) {
        var x = 10 + k * 18;
        ctx.strokeStyle = 'rgba(58,62,92,0.62)'; ctx.lineWidth = 7 - (k % 2) * 2;
        ctx.beginPath(); ctx.moveTo(x, -4); ctx.quadraticCurveTo(x + 8, 30, x - 2, 54 + (k * 13) % 22); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(x + 6, 132); ctx.quadraticCurveTo(x - 2, 112, x + 6, 92 - (k * 11) % 16); ctx.stroke();
      }
    });
    T.registerPainter('loom_moth', function (ctx) {
      // a moth's wing: a band, an eye, dust along the edge
      ctx.fillStyle = 'rgba(120,70,40,0.45)'; ctx.fillRect(0, 84, CELL, 20);
      ctx.fillStyle = 'rgba(255,250,235,0.55)'; ctx.fillRect(0, 104, CELL, 10);
      ctx.fillStyle = 'rgba(60,34,30,0.85)'; ctx.fillRect(40, 28, 48, 44);
      ctx.fillStyle = '#ffd22e'; ctx.fillRect(50, 38, 28, 24);
      ctx.fillStyle = '#2a2028'; ctx.fillRect(58, 44, 12, 12);
    });
    T.registerPainter('loom_jumper', function (ctx) {
      // the jumper's front: a yoke of diamonds
      ctx.fillStyle = 'rgba(255,255,255,0.92)'; ctx.fillRect(0, 34, CELL, 6); ctx.fillRect(0, 74, CELL, 6);
      for (var k = 0; k < 6; k++) {
        ctx.save(); ctx.translate(11 + k * 21.3, 57); ctx.rotate(PI / 4);
        ctx.fillStyle = k % 2 ? '#ffffff' : '#ffd22e'; ctx.fillRect(-7, -7, 14, 14); ctx.restore();
      }
    });
  }

  // ============================================================== helpers
  var frame, child, point, hash, clamp;
  if (Rigs) { frame = Rigs.frame; child = Rigs.child; point = Rigs.point; hash = Rigs.hash; clamp = Rigs.clamp; }
  function smooth(f) { f = f < 0 ? 0 : (f > 1 ? 1 : f); return f * f * (3 - 2 * f); }
  function lerp(a, b, f) { return a + (b - a) * f; }
  function mod(a, n) { return ((a % n) + n) % n; }
  function box(pen, f, x, y, z, w, h, d, c, o) { pen.part(f, 'box', [x, y, z], [w, h, d], c, o); }
  function twistOn(ctx) { var tw = ctx && ctx.twist ? ctx.twist() : null; return !!(tw && tw.on); }
  function play(ctx, name, at, vol) { if (ctx && ctx.sound && at) ctx.sound(name, at, vol === undefined ? 1 : vol); }
  /* The nearest racer to a place (and how far off), up to ``radius``. */
  function nearest(ctx, at, radius, dy) {
    var list = ctx && ctx.players ? ctx.players() : [], best = null, bd = radius;
    for (var i = 0; i < list.length; i++) {
      var q = list[i].pos;
      if (!q || Math.abs(q[1] - at[1]) > (dy || 14)) continue;
      var d = Math.hypot(q[0] - at[0], q[2] - at[2]);
      if (d < bd) { bd = d; best = list[i]; }
    }
    return best ? { who: best, pos: best.pos, d: bd } : null;
  }
  /* The course's machinery at this moment -- the race's own, or (in the picture
     tools, which have no race on) a copy of it run off the wall clock. */
  var spare = null;
  function works(ctx, t) {
    var live = ctx && ctx.machines ? ctx.machines() : null;
    if (live && live.items && live.items.length) return live;
    var ex = ctx && ctx.extra ? ctx.extra() : null;
    if (!SM || !ex || !ex.machines) return null;
    if (!spare || spare.of !== ex) { spare = new SM.Machinery(ex); spare.of = ex; spare.at = null; }
    if (spare.at !== t) { spare.place({ hazard: t, hammer: t, laser: t, beat: t, rates: [1, 1, 1] }); spare.at = t; }
    return spare;
  }
  function one(ctx, t, id) {
    var all = works(ctx, t), m = all && all.byId ? all.byId[id] : null;
    return m ? { m: m, t: all.T[m.clock], def: m.def } : null;
  }
  /* A mannequin of the maps' (through the world's own helper). */
  function person(pen, f, o) {
    var F = global.SkySprintFolk;
    return F && global.Mannequin ? F.person(pen, f, o) : null;
  }

  // ============================================================= machines
  if (SM && Rigs) {
    var phase = SM.phase, keyed = SM.keyed, HALF_W = 1.2, HALF_D = 0.9, HEIGHT = 5.4, TICK = 0.05;
    var inRect = function (r, x, z, pad) { return r[0] - pad <= x && x <= r[1] + pad && r[2] - pad <= z && z <= r[3] + pad; };
    /* A copy of a stock kind with some of it changed. */
    var like = function (kind, changes) {
      var out = {};
      Object.keys(SM.KINDS[kind]).forEach(function (k) { out[k] = SM.KINDS[kind][k]; });
      Object.keys(changes).forEach(function (k) { out[k] = changes[k]; });
      return out;
    };

    // ------------------------------------------------------------- the belt
    /* Who has been woven into the morning: a small figure in their team's
       colour for everybody who comes off the front of the cloth, carried
       away with it (loom_dawn takes them on from there). */
    var woven = [];
    SM.register('loom_belt', {
      clock: 'hammer',
      touch: function (m, body) {
        var s = m.s, pos = body.pos;
        if (body.airborne || !inRect(s.rect, pos[0], pos[2], 0) || !(Math.abs(pos[1] - s.y) < 0.6)) return null;
        var v = SM.p(m, 'v');
        return { push: [v[0], v[1]] };
      },
      draw: function (pen, m, t) {
        if (m.s.drum) this.drum(pen, m, t);
        else if (m.s.cloth) this.cloth(pen, m, t);
        else this.seam(pen, m, t);
      },
      /* A drum of thread turning in its cradle: ridges of it coming over. */
      drum: function (pen, m, t) {
        var s = m.s, r = s.rect, R = s.drum, x = (r[0] + r[1]) / 2, cy = s.y - R, z = (r[2] + r[3]) / 2, len = r[3] - r[2];
        var a = s.v[0] * t / R, light = SM.mix(s.c[0], '#ffffff', 0.35), dark = SM.mix(s.c[0], '#1a1030', 0.3), n = 16;
        for (var k = 0; k < n; k++) {
          var th = a + k * TAU / n, up = Math.cos(th);
          if (up < -0.35) continue;
          pen.part(frame([x + Math.sin(th) * (R + 0.02), cy + up * (R + 0.02), z], 0, 1), 'box', [0, 0, 0],
                   [0.55, 0.16, len - 2.2], k % 4 === 0 ? RED : (k % 2 ? light : dark), { rz: -th });
        }
        for (var e = -1; e <= 1; e += 2) {
          var f = child(frame([x, cy, z + e * (len / 2 - 0.4)], 0, 1), [0, 0, 0], 0, 0, -a);
          pen.part(f, 'cyl', [0, 0, 0], [R * 2.3, 0.9, R * 2.3], BEECH, { rx: H });
          for (var j = 0; j < 4; j++) box(pen, child(f, [0, 0, 0], 0, 0, j * PI / 4), 0, 0, e * 0.5, 0.7, R * 2.0, 0.16, WALNUT);
          pen.part(f, 'cyl', [0, 0, e * 0.55], [1.8, 0.2, 1.8], BRASS, { rx: H, m: 'metal' });
        }
      },
      /* The cloth: row after row of pattern, each locked to it as it runs. */
      cloth: function (pen, m, t) {
        var s = m.s, r = s.rect, run = s.v[0] * t, step = 3.4, y = s.y, zm = (r[2] + r[3]) / 2, half = (r[3] - r[2]) / 2;
        var first = Math.ceil((r[0] - run) / step), last = Math.floor((r[1] - run) / step);
        for (var i = first; i <= last; i++) {
          var x = i * step + run, f = frame([x, y, zm], 0, 1), kind = mod(i, 7), k, z;
          if (kind === 0 || kind === 4) {
            box(pen, f, 0, 0.04, 0, 0.5, 0.06, half * 2 - 0.4, kind ? WELD : LINEN);
            box(pen, f, 1.0, 0.035, 0, 0.22, 0.05, half * 2 - 0.4, MADDER);
          } else if (kind === 1 || kind === 5) {
            for (k = -7; k <= 7; k++) pen.part(f, 'box', [0, 0.045, k * 3.5], [1.4, 0.07, 1.4], k % 2 ? LINEN : MADDER, { ry: PI / 4 });
          } else if (kind === 2) {
            // small birds, flying the way the cloth goes
            for (k = -5; k <= 5; k++) {
              z = k * 4.8;
              pen.part(f, 'box', [0, 0.05, z - 0.62], [0.5, 0.08, 1.5], '#ffffff', { ry: 0.6 });
              pen.part(f, 'box', [0, 0.05, z + 0.62], [0.5, 0.08, 1.5], '#ffffff', { ry: -0.6 });
            }
          } else if (kind === 3) {
            // zig, zag
            for (k = -8; k < 8; k++) pen.part(f, 'box', [0, 0.04, k * 3.3 + 1.65], [0.42, 0.06, 3.7], INDIGO, { ry: k % 2 ? 0.5 : -0.5 });
          } else {
            for (k = -4; k <= 4; k++) {
              z = k * 6;
              pen.part(f, 'box', [0, 0.05, z], [1.5, 0.08, 1.5], WELD);
              pen.part(f, 'box', [0, 0.045, z], [2.6, 0.07, 0.4], WELD);
              pen.part(f, 'box', [0, 0.045, z], [0.4, 0.07, 2.6], WELD);
            }
          }
        }
        // everybody who has come this way, woven in where they left it
        for (var q = woven.length - 1; q >= 0; q--) {
          var w = woven[q], wx = w.x + (run - w.run);
          if (run - w.run > 900 || run < w.run) { woven.splice(q, 1); continue; }
          if (wx < r[1]) figure(pen, frame([wx, y + 0.02, w.z], 0, 1), w.c, true);
        }
      },
      /* The seam: a chalk line in front of the needle, stitches behind it,
         each where the needle put it (it comes down every ``period``). */
      seam: function (pen, m, t) {
        var s = m.s, r = s.rect, v = -s.v[0], y = s.y, zm = (r[2] + r[3]) / 2, x0 = s.seam, k;
        var chalk = mod(-v * t, 3.2);
        for (var x = x0 + chalk; x < r[1] - 0.4; x += 3.2) {
          if (x > x0 + 1) box(pen, frame([x, y, zm], 0, 1), 0, 0.04, 0, 1.7, 0.06, 0.3, '#dfe8ff');
        }
        for (x = r[0] + mod(-v * t, 2.8); x < r[1]; x += 2.8) {
          for (k = -1; k <= 1; k += 2) box(pen, frame([x, y, zm], 0, 1), 0, 0.03, k * 6.2, 1.2, 0.05, 0.3, '#ffffff');
        }
        var needle = null;
        for (k = 0; k < m.course.items.length; k++) if (m.course.items[k].kind === 'loom_needle') needle = m.course.items[k].s;
        if (!needle) return;
        var c = Math.floor((t + (needle.ph || 0)) / needle.period), prev = null;
        for (var j = c + 1; j > c - 8; j--) {
          var at = x0 - v * (t - (j * needle.period - (needle.ph || 0))), spot = needle.spots[mod(j, 2)][1];
          if (j === c + 1) { prev = [x0, y + 0.08, needle.spots[mod(c + 1, 2)][1]]; continue; }
          var q = [Math.max(r[0], at), y + 0.08, spot];
          if (prev && prev[0] > r[0] + 0.1) pen.rod(prev, q, 0.5, RED, null, 'box');
          prev = q;
          if (at < r[0]) break;
        }
      }
    });
    /* A little woven racer, arms up, lying in the cloth. */
    var figure = function (pen, f, c, flat) {
      var g = flat ? child(f, [0, 0, 0], -H, H, 0) : f;
      box(pen, g, 0, 1.5, 0, 1.0, 1.2, 0.1, c);
      box(pen, g, 0, 2.55, 0, 0.7, 0.7, 0.1, '#fff0d0');
      pen.part(g, 'box', [-0.8, 2.4, 0], [0.35, 1.2, 0.1], c, { rz: 0.5 });
      pen.part(g, 'box', [0.8, 2.4, 0], [0.35, 1.2, 0.1], c, { rz: -0.5 });
      pen.part(g, 'box', [-0.35, 0.45, 0], [0.36, 1.1, 0.1], INDIGO_D, { rz: -0.24 });
      pen.part(g, 'box', [0.35, 0.45, 0], [0.36, 1.1, 0.1], INDIGO_D, { rz: 0.24 });
    };

    // ---------------------------------------------------------- the heddles
    SM.register('loom_heddles', like('slats', {
      offset: function (m, k, t) {
        var s = m.s;
        return keyed(SM.p(m, 'keys'), SM.mod(phase(t, s.period, s.ph) - s.slats[k][4] * s.lag, 1));
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, TOP = 26;
        for (var k = 0; k < m.bodies; k++) {
          var q = s.slats[k], x = SM.mod(phase(t, s.period, s.ph) - q[4] * s.lag, 1), off = this.offset(m, k, t);
          var f = frame([q[0], s.y + off, q[1]], 0, 1), w = q[2], half = q[3] / 2;
          var level = Math.abs(off) < 0.05, soon = level && x > 0.34 && x < 0.44;
          // the bar: a plank, the morning laid across it in ribbons
          box(pen, f, 0, -0.55, 0, w, 0.9, q[3], WALNUT_L);
          for (var j = 0; j < 14; j++) {
            var z = -half + (j + 0.5) * q[3] / 14;
            box(pen, f, 0, -0.05, z, w - 0.9, 0.1, q[3] / 14 - 0.1, dawn(Math.abs(z) / 22), { st: 1 });
          }
          // its edges: gold while it will hold you, red as it is about to go
          var lit = soon ? (Math.sin(t * 34) > 0 ? '#ff3a2a' : '#ffffff') : '#ffe27a';
          box(pen, f, -w / 2 + 0.22, 0.03, 0, 0.44, 0.1, q[3], level ? lit : '#6a4a6a', level ? { m: 'neon' } : null);
          box(pen, f, w / 2 - 0.22, 0.03, 0, 0.44, 0.1, q[3], level ? lit : '#6a4a6a', level ? { m: 'neon' } : null);
          // the harp over it: uprights, a top bar, the strings and their eyes
          for (var e = -1; e <= 1; e += 2) {
            box(pen, f, 0, TOP / 2 - 0.6, e * (half + 0.8), 1.5, TOP + 1.2, 1.5, WALNUT);
            box(pen, f, 0, 2.2, e * (half + 0.8), 1.9, 0.8, 1.9, BRASS, { m: 'metal' });
            box(pen, f, 0, TOP - 2, e * (half + 0.8), 1.9, 0.8, 1.9, BRASS, { m: 'metal' });
            pen.part(f, 'sph', [0, TOP + 0.4, e * 27.4], [1.7, 1.7, 1.7], MADDER);
            // the cord it hangs by, over its pulley under the castle
            var gone = 88 - (s.y + off + TOP + 0.8);
            box(pen, f, 0, TOP + 0.8 + gone / 2, e * 25.6, 0.34, gone, 0.34, LINEN);
            var wheel = child(frame([q[0], 87.2, q[1] + e * 25.6], 0, 1), [0, 0, 0], 0, 0, off * 0.8);
            pen.part(wheel, 'cyl', [0, 0, 0], [2.6, 0.7, 2.6], BRASS, { rx: H, m: 'metal' });
            box(pen, wheel, 0, 0, 0, 2.2, 0.3, 0.9, WALNUT_D);
            if (pen.near) {
              for (var h = 0; h < 8; h++) {
                var zz = e * (7.6 + h * 1.62), wob = level ? 0 : Math.sin(t * 40 + h + k) * 0.03;
                box(pen, f, wob, TOP / 2, zz, 0.12, TOP - 1, 0.12, LINEN);
                box(pen, f, wob, 9.5 + (h % 2), zz, 0.3, 0.9, 0.42, BRASS, { m: 'metal' });
              }
            }
          }
          box(pen, f, 0, TOP, 0, 1.6, 1.6, 54.6, WALNUT_L);
          box(pen, f, 0, TOP + 0.02, 0, 1.7, 0.5, 54.0, MADDER);
          // the number of the shaft, in bobbins, on the top bar
          if (level && (m.st.up = m.st.up || {})[k] !== 1) {
            m.st.up[k] = 1;
            if (k % 3 === 0) play(ctx, 'ss_loom_clack', [q[0], s.y, q[1]], 0.35);
          } else if (!level) (m.st.up = m.st.up || {})[k] = 0;
        }
      }
    }));

    // ----------------------------------------------------------- the beater
    var PULL = 0.50, HIT = 0.60, HOLD = 0.70;
    SM.register('loom_beater', {
      clock: 'hammer',
      init: function (m) {
        var s = m.s, rows = [], z = -s.half;
        m.bodies = 1;
        s.doors.slice().sort(function (a, b) { return a[0] - b[0]; }).forEach(function (d) {
          rows.push([0, (z + d[0]) / 2, s.th, d[0] - z, 0.12, s.h]);
          rows.push([0, (d[0] + d[1]) / 2, s.th, d[1] - d[0], s.dh, s.h]);
          z = d[1];
        });
        rows.push([0, (z + s.half) / 2, s.th, s.half - z, 0.12, s.h]);
        m.st.rows = rows;
      },
      out: function (m, t) {
        var x = phase(t, m.s.period, m.s.ph);
        if (x < PULL) return 0;
        if (x < HIT) { var f = (x - PULL) / (HIT - PULL); return f * f; }
        if (x < HOLD) return 1;
        return 1 - SM.smooth((x - HOLD) / (1 - HOLD));
      },
      pose: function (m, k, t) { var p = m.s.p; return [p[0] + m.s.reach * this.out(m, t), p[1], p[2], 0]; },
      shapes: function (m) { return m.st.rows; },
      touch: function (m, body, t) {
        var s = m.s, pos = body.pos, x = s.p[0] + s.reach * this.out(m, t), off = pos[2] - s.p[2], at = phase(t, s.period, s.ph);
        var door = s.doors.some(function (d) { return d[0] + HALF_D * 0.6 <= off && off <= d[1] - HALF_D * 0.6; });
        if (door && Math.abs(pos[0] - x) < 1.2 && Math.abs(pos[1] - s.p[1]) < 6) return null;
        var gap = pos[0] - x - s.th / 2 - HALF_W;
        if (door || Math.abs(off) > s.half || !(-0.8 < gap && gap < 1.6) || !(HIT - 0.035 <= at && at <= HIT + 0.05) ||
            !(-0.5 < pos[1] - s.p[1] && pos[1] - s.p[1] < 7)) return null;
        return { fling: [s.fling[0], s.fling[1], 0, s.fling[2]], legs: 0.5, e: 'beat' };
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, f = SM.frame(m, 0, t), at = phase(t, s.period, s.ph), y0 = s.p[1];
        var tell = at > PULL - 0.16 && at < PULL ? 1 - (PULL - at) / 0.16 : 0;
        // the race it stands on, the rail along its top, the reeds between
        m.st.rows.forEach(function (r, i) {
          var z = r[1], w = r[3];
          if (r[4] > 1) {                          // over a door: the lintel and its frame
            box(pen, f, 0, (r[4] + r[5]) / 2, z, s.th, r[5] - r[4], w, WALNUT_L);
            box(pen, f, 0, r[4] + 0.5, z, s.th + 0.3, 1.0, w, tell ? '#ff5a3a' : SAFFRON, { m: 'neon' });
            for (var q = -1; q <= 1; q += 2) box(pen, f, 0, r[4] / 2, z + q * (w / 2 + 0.05), s.th + 0.2, r[4], 0.5, SAFFRON);
            box(pen, f, s.th / 2 + 0.06, r[4] + 3.4, z, 0.1, 2.6, 2.6, MADDER, { rx: PI / 4 });
            return;
          }
          box(pen, f, 0, 0.12 + 0.8, z, s.th, 1.6, w, WALNUT);
          box(pen, f, 0, s.h - 1.0, z, s.th, 2.0, w, WALNUT);
          box(pen, f, 0, 1.9, z, s.th * 0.7, 0.4, w, BRASS, { m: 'metal' });
          box(pen, f, 0, s.h - 2.3, z, s.th * 0.7, 0.4, w, BRASS, { m: 'metal' });
          var n = Math.max(2, Math.round(w / 1.05));
          for (var j = 0; j < n; j++) {
            box(pen, f, 0, s.h / 2, z - w / 2 + (j + 0.5) * w / n, 0.9, s.h - 4.2, 0.26, j % 2 ? STEEL : '#eef2fa', { m: 'metal' });
          }
          // (behind them, faintly: you do not get through that)
          box(pen, f, 0, s.h / 2, z, 0.12, s.h - 4.2, w, '#9a5aff', { a: 0.16, m: 'glass' });
        });
        box(pen, f, 0, s.h + 0.7, 0, 2.4, 1.4, s.half * 2 + 5, WALNUT_L);
        for (var e = -1; e <= 1; e += 2) {
          // the shoes that run on the rails, the swords up to its beam
          box(pen, f, 0, 1.6, e * (s.half + 1.9), 4.4, 1.6, 2.2, IRON, { m: 'metal' });
          box(pen, f, 0, s.h / 2 + 1, e * (s.half + 1.9), 1.4, s.h, 1.4, WALNUT);
          var top = [s.p[0] - 1.0, 85, s.p[2] + e * (s.half - 1.5)];
          pen.rod(point(f, [0, s.h + 1, e * (s.half - 1.5)]), top, 1.0, WALNUT_L, null, 'box');
          pen.part(frame(top, 0, 1), 'cyl', [0, 0, 0], [2.2, 1.6, 2.2], BRASS, { rx: H, m: 'metal' });
        }
        var c = Math.floor((t + (s.ph || 0)) / s.period);
        if (at >= HIT && at < HIT + 0.1 && m.st.hit !== c) { m.st.hit = c; m.st.at = t; play(ctx, 'ss_loom_beat', f.p, 0.9); }
        // lint jumping off the fell as it lands
        var age = m.st.at === undefined ? 9 : t - m.st.at;
        if (age >= 0 && age < 0.6 && pen.near) {
          for (var k = 0; k < 22; k++) {
            var u = age / 0.6;
            pen.part(frame([s.p[0] + s.reach + 1.4 + u * 4 * hash(k), y0 + 0.3 + u * 6 * hash(k * 3.1) - u * u * 5, s.p[2] + (k / 21 - 0.5) * 52], k, 1),
                     'box', [0, 0, 0], [0.4, 0.4, 0.4], k % 3 ? '#fff6dc' : dawn(k / 22), { a: 1 - u });
          }
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'beat') play(ctx, 'ss_loom_launch', SM.where(ctx, msg), msg.me ? 1 : 0.5); }
    });

    // ------------------------------------------------------- balls of yarn
    /* A ball of yarn in frame f: the ball, and turns of yarn round it. */
    var ball = function (pen, f, R, c, dark) {
      pen.part(f, 'sph', [0, 0, 0], [R * 2, R * 2, R * 2], c);
      for (var k = 0; k < 5; k++) {
        pen.part(f, 'torus', [0, 0, 0], [R * 2.08, R * 0.5, R * 2.08], k % 2 ? dark : c,
                 { rx: 0.4 + k * 1.1, ry: k * 0.9, rz: k * 0.7 });
      }
    };
    SM.register('loom_yarn', {
      clock: 'laser',
      ball: function (m, t) {
        var s = m.s, u = SM.mod(t + (s.ph || 0), s.period) / s.travel;
        if (u > 1) return null;
        var a = s.a, b = s.b;
        return [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + s.r, a[2] + (b[2] - a[2]) * u, u];
      },
      touch: function (m, body, t) {
        var s = m.s, pos = body.pos, c = this.ball(m, t), r = s.r;
        if (c && pos[1] < c[1] + r * 0.86 && pos[1] + HEIGHT > c[1] - r && Math.hypot(pos[0] - c[0], pos[2] - c[2]) < r + 1.0) {
          var d = Math.hypot(s.b[0] - s.a[0], s.b[2] - s.a[2]) || 1;
          return { knock: [(s.b[0] - s.a[0]) / d, (s.b[2] - s.a[2]) / d, 32, 15], e: 'bowled' };
        }
        return null;
      },
      draw: function (pen, m, t, ctx) {
        if (!SM.live(m)) return;
        var s = m.s, c = this.ball(m, t), a = s.a, b = s.b, len = Math.hypot(b[0] - a[0], b[2] - a[2]), yaw = Math.atan2(b[0] - a[0], b[2] - a[2]);
        var cyc = Math.floor((t + (s.ph || 0)) / s.period);
        if (c && m.st.go !== cyc) { m.st.go = cyc; play(ctx, s.gold ? 'ss_loom_shot' : 'ss_loom_bat', a, 0.7); }
        if (s.gold) {
          // where it is going to shoot across: a line of light first
          var till = s.period - SM.mod(t + (s.ph || 0), s.period), warn = !c && till < 0.7;
          var mid = [(a[0] + b[0]) / 2, a[1] + 0.12, (a[2] + b[2]) / 2];
          pen.part(frame(mid, yaw, 1), 'box', [0, 0, 0], [0.5, 0.08, len], '#ffd75a', { m: 'neon', a: warn ? 0.45 + 0.4 * Math.sin(t * 40) : 0.25 });
          if (!c) return;
          var g = frame([c[0], c[1], c[2]], yaw, 1), R = s.r;
          box(pen, g, 0, 0, 0, R * 1.5, R * 1.1, R * 3.4, '#ffd75a', { m: 'metal' });
          box(pen, g, 0, 0.1, 0, R * 0.8, R * 1.2, R * 2.0, RED);
          pen.part(g, 'cone', [0, 0, R * 2.5], [R * 1.3, R * 1.8, R * 1.0], '#fff0a0', { rx: H, m: 'metal' });
          pen.part(g, 'cone', [0, 0, -R * 2.5], [R * 1.3, R * 1.8, R * 1.0], '#fff0a0', { rx: -H, m: 'metal' });
          for (var k = 1; k < 7; k++) box(pen, g, 0, 0, -k * 2.6 - 2, R * (1.2 - k * 0.15), R * (0.9 - k * 0.1), 2.4, '#ffe88a', { m: 'neon', a: 0.42 - k * 0.055 });
          return;
        }
        if (!c) return;
        // off the edge of the cloth it drops away
        var gone = Math.max(0, (c[3] * len - (len - 6)) / 6), f = child(frame([c[0], c[1] - gone * gone * 9, c[2]], yaw, 1), [0, 0, 0], c[3] * len / s.r, 0, 0.3);
        ball(pen, f, s.r, s.c[0], s.c[1]);
        // the end of it, trailing back to the paw it left
        var q = [c[0], c[1] - s.r * 0.8, c[2]], w = [a[0], a[1] + 0.3, a[2]];
        for (var j = 0; j < 5; j++) {
          var u0 = j / 5, u1 = (j + 1) / 5, sw = function (u) { return Math.sin(u * 9 + t * 2) * 0.8 * (1 - u); };
          pen.rod([lerp(q[0], w[0], u0) + sw(u0), lerp(q[1], w[1], u0) + 0.0, lerp(q[2], w[2], u0)],
                  [lerp(q[0], w[0], u1) + sw(u1), lerp(q[1], w[1], u1) + 0.0, lerp(q[2], w[2], u1)], 0.3, s.c[0], null, 'box');
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'bowled') play(ctx, m.s.gold ? 'ss_loom_launch' : 'ss_loom_flump', SM.where(ctx, msg), msg.me ? 1 : 0.5); }
    });

    // ------------------------------------------------------------- skeins
    /* A hank of yarn hanging in frame f from its top: loops, a tie, a twist. */
    var hank = function (pen, f, w, h, d, c, wet, t) {
      var dark = SM.mix(c, '#000020', 0.28), light = SM.mix(c, '#ffffff', 0.3);
      for (var k = 0; k < 6; k++) {
        var x = (k - 2.5) * w / 6;
        box(pen, f, x, -h / 2, (k % 2 - 0.5) * d * 0.3, w / 6 * 0.96, h - (k % 3) * 0.3, d * 0.62, k % 3 === 0 ? dark : (k % 3 === 1 ? c : light));
      }
      box(pen, f, 0, -h * 0.3, 0, w * 1.06, 0.6, d * 1.04, LINEN);
      if (wet && pen.near) {
        for (var j = 0; j < 4; j++) {
          var u = mod(t * 0.9 + hash(j * 3.7 + f.p[2]), 1);
          box(pen, f, (hash(j * 9.1) - 0.5) * w, -h - u * u * 7, (hash(j * 5.3) - 0.5) * d, 0.22, 0.5, 0.22, c);
        }
      }
    };
    SM.register('loom_skein', {
      clock: 'hammer',
      swing: function (m, t) {
        var a = 2 * Math.PI * (t / m.s.period) + (m.s.ph || 0);
        return [m.s.amp * Math.sin(a), Math.cos(a)];
      },
      middle: function (m, t) {
        var th = this.swing(m, t)[0], p = m.s.p;
        return [p[0] + Math.sin(th) * m.s.len, p[1] - Math.cos(th) * m.s.len, p[2]];
      },
      touch: function (m, body, t) {
        var pos = body.pos, h = m.s.head, c = this.middle(m, t);
        if (Math.abs(pos[2] - c[2]) < h[2] / 2 + HALF_D && Math.abs(pos[0] - c[0]) < h[0] / 2 + HALF_W &&
            pos[1] < c[1] + h[1] / 2 && pos[1] + HEIGHT > c[1] - h[1] / 2) {
          return { knock: [this.swing(m, t)[1] > 0 ? 1 : -1, 0, 34, 15], e: 'slapped' };
        }
        return null;
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, th = this.swing(m, t)[0], f = child(frame(s.p, 0, 1), [0, 0, 0], 0, 0, th);
        box(pen, f, 0, -(s.len - s.head[1] / 2) / 2, 0, 0.4, s.len - s.head[1] / 2, 0.4, LINEN);
        pen.part(f, 'cyl', [0, 0, 0], [1.5, 1.4, 1.5], BRASS, { rx: H, m: 'metal' });
        hank(pen, child(f, [0, -s.len + s.head[1] / 2, 0], 0, 0, 0), s.head[0], s.head[1], s.head[2], s.c[0], true, t);
        var side = this.swing(m, t)[1] > 0 ? 1 : -1;
        if (m.st.way !== side) { m.st.way = side; play(ctx, 'ss_loom_creak', s.p, 0.3); }
        // a puddle under it
        pen.part(frame([s.p[0], s.p[1] - s.len - s.head[1] / 2 - 1.36, s.p[2]], 0, 1), 'cyl', [0, 0, 0], [6.4, 0.06, 3.0], s.c[0], { a: 0.5, m: 'glass' });
      },
      heard: function (m, e, msg, ctx) { if (e === 'slapped') play(ctx, 'ss_loom_slap', SM.where(ctx, msg), msg.me ? 1 : 0.5); }
    });

    // ------------------------------------------- the sewing machine's needle
    SM.register('loom_needle', like('stamp', {
      draw: function (pen, m, t, ctx) {
        var s = m.s, h = this.head(m, 0, t), x = h[4], f = frame([h[0], s.y + h[1], h[2]], 0, 1), up = 15.4 - h[1];
        // the bar out of the head, the clamp, the needle, the thread through it
        pen.part(f, 'cyl', [0, 8.4 + (up - 8.4) / 2, 0], [1.9, Math.max(0.2, up - 8.4), 1.9], STEEL, { m: 'metal' });
        pen.part(f, 'cyl', [0, 8.2, 0], [2.8, 1.8, 2.8], BRASS, { m: 'metal' });
        box(pen, f, 1.6, 8.2, 0, 0.9, 0.7, 0.7, IRON, { m: 'metal' });
        pen.part(f, 'cyl', [0, 5.6, 0], [1.25, 3.8, 1.25], '#f4f8ff', { m: 'metal' });
        pen.part(f, 'cyl', [0, 2.6, 0], [0.95, 2.6, 0.95], '#f4f8ff', { m: 'metal' });
        pen.part(f, 'cone', [0, 0.65, 0], [0.95, 1.4, 0.95], '#ffffff', { rx: PI, m: 'metal' });
        box(pen, f, 0, 2.5, 0, 0.3, 1.2, 1.1, INK);
        pen.rod(point(f, [0.5, 2.5, 0.2]), [h[0] + 0.4, s.y + 15.4, h[2]], 0.22, RED, null, 'box');
        // where it comes down next, and the other side, which is where to be
        var spot = s.spots[h[3]], k = clamp((x - 0.3) / 0.7, 0, 1), g = frame([spot[0], s.y, spot[1]], 0, 1);
        if (x > 0.24) {
          var on = x > 0.62 ? 0.35 + 0.35 * Math.sin(t * 30) : 0.18 + 0.2 * k;
          box(pen, g, 0, 0.09, 0, s.w, 0.05, s.d, '#ff3a2a', { m: 'neon', a: on });
          pen.part(g, 'torus', [0, 0.16, 0], [7 - 4 * k, 0.4, 7 - 4 * k], '#ffffff', { m: 'neon', a: 0.6 });
        }
        // the hole it left
        if (x < 0.3) pen.part(frame([h[0], s.y, h[2]], 0, 1), 'cyl', [0, 0.1, 0], [1.8 + x * 6, 0.05, 1.8 + x * 6], '#ffffff', { a: 0.6 * (1 - x / 0.3), m: 'neon' });
        if (m.st.n !== h[5]) { m.st.n = h[5]; if (x < 0.25) play(ctx, 'ss_loom_stitch', [h[0], s.y, h[2]], 0.75); }
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'stamped') return;
        play(ctx, 'ss_loom_prick', SM.where(ctx, msg), msg.me ? 1 : 0.5);
        if (msg.me && ctx.toast) ctx.toast('Ow! Go by on the side it has just left', 'bad');
      }
    }));

    // --------------------------------------------- the embroiderer's needle
    var STAB = [[0, 0], [0.46, 0], [0.50, 0.10], [0.60, 0.10], [0.65, 1], [0.76, 1], [0.92, 0], [1, 0]];
    SM.register('loom_stab', {
      clock: 'hammer',
      out: function (m, t) { return keyed(STAB, phase(t, m.s.period, m.s.ph)); },
      touch: function (m, body, t) {
        var s = m.s, pos = body.pos, nx = s.n[0], nz = s.n[1], dx = pos[0] - s.p[0], dz = pos[2] - s.p[2];
        var ahead = dx * nx + dz * nz, side = Math.abs(dx * nz - dz * nx), flat = Math.abs(nx) > 0.5;
        var half = flat ? HALF_W : HALF_D, across = flat ? HALF_D : HALF_W, out = this.out(m, t);
        var lane = side < s.w / 2 + across && -1 < ahead && ahead < s.reach + half && pos[1] < s.p[1] + s.h && pos[1] + HEIGHT > s.p[1];
        if (lane && ahead - half < out * s.reach && out > 0.16) return { knock: [nx, nz, 26, 13], e: 'stabbed' };
        return null;
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, out = this.out(m, t), x = phase(t, s.period, s.ph), yaw = Math.atan2(s.n[0], s.n[1]);
        var shake = x > 0.5 && x < 0.6 ? Math.sin(t * 70) * 0.12 : 0, f = frame([s.p[0], s.p[1] + s.h / 2 + shake, s.p[2]], yaw, 1);
        var L = out * s.reach;
        // where it will come through
        pen.part(f, 'cyl', [0, 0, 0.05], [2.4, 0.16, 2.4], x > 0.42 && x < 0.66 ? '#ff3a2a' : s.c[1], { rx: H, m: 'neon', a: x > 0.42 && x < 0.66 ? 0.95 : 0.5 });
        if (L > 0.1) {
          pen.part(f, 'cyl', [0, 0, (L - 1.6) / 2], [1.1, Math.max(0.2, L - 1.6), 1.1], STEEL, { rx: H, m: 'metal' });
          pen.part(f, 'cone', [0, 0, Math.max(0.2, L - 0.8)], [1.1, 1.8, 1.1], '#ffffff', { rx: H, m: 'metal' });
          pen.rod(point(f, [0, 0.4, 0]), point(f, [Math.sin(t * 5) * 0.4, 1.0, L * 0.6]), 0.24, s.c[1], null, 'box');
        }
        // the floor in front of it, marked
        box(pen, f, 0, -s.h / 2 - 1.0 + 0.05, s.reach / 2, s.w, 0.06, s.reach, '#ff3a2a', { m: 'neon', a: x > 0.44 && x < 0.78 ? 0.42 : 0.14 });
        var c = Math.floor((t + (s.ph || 0)) / s.period);
        if (x > 0.6 && x < 0.7 && m.st.c !== c) { m.st.c = c; play(ctx, 'ss_loom_stitch', s.p, 0.5); }
      },
      heard: function (m, e, msg, ctx) { if (e === 'stabbed') play(ctx, 'ss_loom_prick', SM.where(ctx, msg), msg.me ? 1 : 0.5); }
    });

    // --------------------------------------------------------- the dye vats
    var DYES = ['#4a78ff', '#ffd22e', '#ff3a4a'];
    SM.register('loom_dip', {
      clock: 'hammer',
      touch: function (m, body, t) {
        var pos = body.pos;
        for (var i = 0; i < m.s.pools.length; i++) {
          var p = m.s.pools[i];
          if (!inRect(p.rect, pos[0], pos[2], 0) || !(p.y0 <= pos[1] && pos[1] < p.y)) continue;
          var to = p.to, air = 1.15, up = (to[1] - pos[1]) / air + 0.5 * SM.GRAVITY * (air + TICK);
          return { fling: [(to[0] - pos[0]) / air, up, (to[2] - pos[2]) / air, air + 0.3], legs: 0, e: 'dyed', n: p.n };
        }
        return null;
      },
      /* Whoever has been in goes about for a while in what they fell in:
         drips off them, and a footprint for every step. */
      draw: function (pen, m, t, ctx) {
        var who = m.st.who || (m.st.who = {}), prints = m.st.prints || (m.st.prints = []), now = Rigs.clock();
        Object.keys(who).forEach(function (id) {
          var w = who[id], age = now - w.at, pos = ctx && ctx.playerPos ? ctx.playerPos(w.id) : null;
          if (age > 16 || !pos) { if (age > 16) delete who[id]; return; }
          if (age < 1.0) {
            for (var k = 0; k < 16; k++) {
              var a = k * 2.4, u = age;
              box(pen, frame([w.p[0] + Math.cos(a) * u * (4 + k % 5), w.p[1] + 1 + (10 + k % 6) * u - 16 * u * u, w.p[2] + Math.sin(a) * u * (4 + k % 5)], a, 1),
                  0, 0, 0, 0.6, 0.6, 0.6, DYES[w.n], { a: 1 - u });
            }
          }
          var fade = Math.min(1, (16 - age) / 5);
          for (var d = 0; d < 6; d++) {
            var v = mod(t * 1.3 + d / 6, 1);
            box(pen, frame([pos[0] + Math.sin(d * 2.1 + now) * 0.9, pos[1] + 4.6 - v * 4.4, pos[2] + Math.cos(d * 2.1 + now) * 0.7], 0, 1), 0, 0, 0,
                0.26, 0.55, 0.26, DYES[w.n], { a: fade });
          }
          if (!w.last || Math.hypot(pos[0] - w.last[0], pos[2] - w.last[2]) > 1.9) {
            var yaw = w.last ? Math.atan2(pos[0] - w.last[0], pos[2] - w.last[2]) : 0, side = (w.foot = -(w.foot || 1)) * 0.5;
            if (w.last && Math.abs(pos[1] - w.last[1]) < 0.4) {
              prints.push([pos[0] + Math.cos(yaw) * side, pos[1] + 0.05, pos[2] - Math.sin(yaw) * side, yaw, now, w.n]);
              if (prints.length > 90) prints.shift();
            }
            w.last = [pos[0], pos[1], pos[2]];
          }
        });
        for (var i = prints.length - 1; i >= 0; i--) {
          var q = prints[i], old = now - q[4];
          if (old > 14 || old < 0) { prints.splice(i, 1); continue; }
          var f = frame([q[0], q[1], q[2]], q[3], 1), al = Math.min(1, (14 - old) / 6);
          box(pen, f, 0, 0, 0.18, 0.72, 0.05, 0.9, DYES[q[5]], { a: al });
          box(pen, f, 0, 0, -0.62, 0.6, 0.05, 0.5, DYES[q[5]], { a: al });
        }
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'dyed') return;
        var at = SM.where(ctx, msg), n = msg.n || 0;
        (m.st.who = m.st.who || {})[msg.id] = { id: msg.id, at: Rigs.clock(), p: at || [0, -999, 0], n: n };
        play(ctx, 'ss_loom_splosh', at, msg.me ? 1 : 0.5);
        if (msg.me && ctx.toast) ctx.toast(['You are indigo now', 'You are yellow now', 'You are madder now'][n], '');
      }
    });

    // ------------------------------------------------------------ the cards
    SM.register('loom_cards', {
      clock: 'hammer',
      init: function (m) {
        var s = m.s;
        m.x0 = s.rect[0]; m.x1 = s.rect[1]; m.z0 = s.rect[2]; m.z1 = s.rect[3];
        m.col = (m.x1 - m.x0) / s.cols;
        m.bodies = Math.ceil((m.z1 - m.z0) / s.pitch - 1e-9) + 1;
        m.rows = s.punched.map(function (holes) {
          var half = (m.x1 - m.x0) / 2, w = s.hole[0] / 2, out = [], x = -half;
          holes.slice().sort(function (a, b) { return a - b; }).forEach(function (c) {
            var mid = -half + (c + 0.5) * m.col;
            if (mid - w - x > 0.05) out.push([x, mid - w]);
            x = mid + w;
          });
          if (half - x > 0.05) out.push([x, half]);
          return out;
        });
      },
      number: function (m, k, t) {
        var last = Math.ceil(m.s.v * t / m.s.pitch) - 1;
        return last - SM.mod(last - k, m.bodies);
      },
      pose: function (m, k, t) {
        var j = this.number(m, k, t);
        return [(m.x0 + m.x1) / 2, m.s.y, m.z1 + (j + 0.5) * m.s.pitch - m.s.v * t, 0];
      },
      shapes: function (m, k, t) {
        var s = m.s, half = s.pitch / 2 - 0.15, w = m.x1 - m.x0, long = s.hole[1] / 2, z = this.pose(m, k, t)[2];
        var lo = m.z0 - z, hi = m.z1 - z, out = [];
        var row = m.rows[SM.mod(this.number(m, k, t), m.rows.length)];
        [[-half, -long, -w / 2, w / 2], [long, half, -w / 2, w / 2]].concat(row.map(function (r) { return [-long, long, r[0], r[1]]; }))
          .forEach(function (q) {
            var u0 = Math.max(q[0], lo), u1 = Math.min(q[1], hi);
            if (u1 - u0 > 0.02) out.push([(q[2] + q[3]) / 2, (u0 + u1) / 2, q[3] - q[2], u1 - u0, -s.h, 0]);
          });
        return out;
      },
      touch: function (m, body) {
        var pos = body.pos, y = m.s.y;
        if (m.x0 - 0.5 < pos[0] && pos[0] < m.x1 + 0.5 && m.z0 - 0.5 < pos[2] && pos[2] < m.z1 + 0.5 && y - 13 < pos[1] && pos[1] < y - 3.4) {
          return { back: true, e: 'dropped' };
        }
        return null;
      },
      draw: function (pen, m, t, ctx) {
        var s = m.s, w = m.x1 - m.x0, long = s.hole[1], y = s.y, xm = (m.x0 + m.x1) / 2;
        for (var k = 0; k < m.bodies; k++) {
          var f = SM.frame(m, k, t), j = this.number(m, k, t), holes = s.punched[SM.mod(j, s.punched.length)], z = f.p[2];
          this.shapes(m, k, t).forEach(function (b) {
            box(pen, f, b[0], -s.h / 2, b[1], b[2], s.h, b[3], mod(j, 2) ? '#ffe9c0' : '#ffdfa6', { st: 1 });
          });
          var inside = function (u) { return z + u > m.z0 + 0.3 && z + u < m.z1 - 0.3; };
          // each hole's rim, red, so that a hole reads as a hole
          holes.forEach(function (c) {
            var x = m.x0 + (c + 0.5) * m.col - xm, hw = s.hole[0] / 2;
            for (var e = -1; e <= 1; e += 2) {
              if (inside(e * long / 2)) box(pen, f, x, 0.03, e * (long / 2 + 0.16), s.hole[0] + 0.6, 0.08, 0.32, MADDER);
              var a = Math.max(-long / 2, m.z0 - z), b = Math.min(long / 2, m.z1 - z);
              if (b - a > 0.2) box(pen, f, x + e * (hw + 0.16), 0.03, (a + b) / 2, 0.32, 0.08, b - a, MADDER);
            }
          });
          // what was not punched, marked; the lacing between one card and the next
          for (c = 0; c < s.cols; c++) {
            if (holes.indexOf(c) >= 0 || !inside(0)) continue;
            pen.part(f, 'cyl', [m.x0 + (c + 0.5) * m.col - xm, 0.03, 0], [2.2, 0.06, 2.2], '#f2c98a');
          }
          if (inside(-s.pitch / 2)) {
            box(pen, f, 0, 0.02, -s.pitch / 2, w, 0.05, 0.36, WALNUT_D);
            for (var c = 0; c < 9; c++) box(pen, f, -w / 2 + (c + 0.5) * w / 9, 0.06, -s.pitch / 2, 0.4, 0.12, 1.5, LINEN);
          }
        }
        // the rollers it comes up over and goes down by, the chain hanging off them
        for (var q = -1; q <= 1; q += 2) {
          var zr = q < 0 ? m.z0 : m.z1, r = frame([xm, y - 3.4, zr + q * 0.2], 0, 1), g = child(r, [0, 0, 0], -s.v * t / 3, 0, 0);
          pen.part(g, 'cyl', [0, 0, 0], [6.0, w + 1.6, 6.0], BRASS_D, { rz: H, m: 'metal' });
          for (var i = 0; i < 6; i++) box(pen, child(g, [0, 0, 0], i * PI / 3, 0, 0), 0, 2.95, 0, w, 0.3, 0.7, BRASS, { m: 'metal' });
          for (var h = 0; h < 3; h++) {
            var down = mod(h * s.pitch * 0.62 + q * s.v * t * -1, s.pitch * 1.86);
            box(pen, frame([xm, y - 5.4 - down, zr + q * 3.0], 0, 1), 0, 0, 0, w, s.pitch * 0.58, 0.3, h % 2 ? '#ffe9c0' : '#ffdfa6');
          }
        }
        if (Math.floor(t * s.v / s.pitch) !== m.st.n) { m.st.n = Math.floor(t * s.v / s.pitch); play(ctx, 'ss_loom_clack', [xm, y, m.z0], 0.6); }
      },
      heard: function (m, e, msg, ctx) {
        if (e !== 'dropped') return;
        play(ctx, 'ss_loom_drop', SM.where(ctx, msg), msg.me ? 1 : 0.5);
        if (msg.me && ctx.toast) ctx.toast('Through a hole in the pattern', 'bad');
      }
    });

    // (the server's own business: nothing to see)
    SM.register('loom_catch', { clock: 'hammer', draw: function () {} });

    // ================================================ how the stock ones look
    /* The Spinning Wheel's treads: a board in a stirrup, hung between the rims. */
    SM.look('loom_tread', {
      draw: function (pen, m, t) {
        var s = m.s, c = s.c, w = s.size[0], d = s.size[2];
        for (var k = 0; k < m.bodies; k++) {
          var f = SM.frame(m, k, t), swing = Math.sin(t * 1.7 + k) * 0.02;
          if (!f) continue;
          box(pen, f, 0, -0.6, 0, w, 1.2, d, k % 2 ? c[0] : LINEN, { st: 1 });
          box(pen, f, 0, 0.05, 0, w * 0.42, 0.1, d - 0.8, DAWN[(k * 3 + 1) % 10], null);
          box(pen, f, 0, 0.07, 0, w * 0.2, 0.1, d - 0.8, DAWN[(k * 3 + 3) % 10], null);
          for (var e = -1; e <= 1; e += 2) {
            box(pen, f, e * (w / 2 + 0.12), -0.6, 0, 0.24, 0.9, d, c[1]);
            box(pen, f, 0, -0.5, e * (d / 2 + 0.3), 2.0, 1.4, 0.6, c[3]);
            pen.part(f, 'cyl', [0, -0.5, e * (d / 2 + 1.0)], [1.1, 1.2, 1.1], c[2], { rx: H, m: 'metal' });
          }
          // a lantern under it
          box(pen, child(f, [0, -1.2, 0], 0, 0, swing), 0, -0.8, 0, 1.0, 1.1, 1.0, '#ffe08a', { m: 'neon' });
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) { play(ctx, 'ss_loom_creak', SM.where(ctx, msg), 0.8); return true; } return false; }
    });

    /* Balls of yarn afloat in the indigo, a felt mat on top of each to stand on. */
    SM.look('loom_ball', {
      draw: function (pen, m, t) {
        var c = m.s.c;
        for (var k = 0; k < m.bodies; k++) {
          var f = SM.frame(m, k, t), z0 = m.s.pts[0][2], roll = (f.p[2] - z0) / 5;
          if (!f) continue;
          ball(pen, child(f, [0, -5.05, 0], roll * 0.35, 0, Math.sin(t * 0.8 + m.id) * 0.08), 4.9, c[0], c[1]);
          pen.part(f, 'cyl', [0, -0.2, 0], [7.6, 0.4, 7.6], c[1]);
          pen.part(f, 'cyl', [0, -0.1, 0], [6.6, 0.24, 6.6], '#fff6e2');
          for (var q = 0; q < 12; q++) {
            var a = q / 12 * TAU;
            box(pen, child(f, [Math.cos(a) * 3.5, 0.03, Math.sin(a) * 3.5], 0, -a, 0), 0, 0, 0, 0.24, 0.06, 0.9, MADDER);
          }
          // the ring it makes in the dye
          var u = mod(t * 0.5 + k * 0.4 + m.id * 0.2, 1), y = m.s.pts[0][1] - 1.62;
          pen.part(frame([f.p[0], y, f.p[2]], 0, 1), 'torus', [0, 0, 0], [9 + u * 6, 0.24, 9 + u * 6], '#9ab8ff', { a: 0.6 * (1 - u), m: 'glass' });
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) { play(ctx, 'ss_loom_flump', SM.where(ctx, msg), 0.6); return true; } return false; }
    });

    /* The madder kettle: its valve rattles, its lid goes up on a column of pink steam. */
    SM.look('loom_steam', {
      draw: function (pen, m, t, ctx) {
        var s = m.s, def = SM.KINDS.spout, f = frame(def.foot(m, t), 0, 1), x = phase(t, s.period, s.ph), on = SM.p(m, 'on_for'), rise = SM.p(m, 'rise'), r = s.r;
        var blow = def.blowing(m, t), soon = blow < 0 ? clamp(1 - (1 - x) * s.period / 1.1, 0, 1) : 0, k;
        pen.part(f, 'torus', [0, 0.16, 0], [r * 2.3, 0.9, r * 2.3], BRASS, { m: 'metal' });
        if (blow >= 0) {
          var h = rise * Math.min(1, blow * 6) * (blow > 0.86 ? (1 - blow) / 0.14 : 1);
          for (k = 0; k < 16; k++) {
            var u = mod(t * 1.5 + k / 16, 1), sw = r * (0.7 + u * 0.9), a = k * 2.4 + t;
            pen.part(f, 'sph', [Math.cos(a) * r * 0.35 * u, u * h, Math.sin(a) * r * 0.35 * u], [sw * 1.7, sw * 1.5, sw * 1.7], k % 3 ? '#ffe6e0' : '#ff9a8a', { a: 0.40 * (1 - u * 0.6) });
          }
          pen.part(f, 'cyl', [0, h / 2, 0], [r * 0.9, h, r * 0.9], '#fff4ee', { a: 0.45 });
          var lid = child(f, [0, h + 0.4, 0], Math.sin(t * 9) * 0.12, t * 3, Math.sin(t * 7) * 0.12);
          pen.part(lid, 'cyl', [0, 0, 0], [r * 2.0, 0.5, r * 2.0], COPPERY, { m: 'metal' });
          pen.part(lid, 'sph', [0, 0.6, 0], [1.2, 1.0, 1.2], BRASS, { m: 'metal' });
        } else {
          var j = soon * Math.sin(t * 60) * 0.18, l2 = child(f, [0, 0.18 + Math.abs(j) * 1.4, 0], j * 0.4, 0, j * 0.3);
          pen.part(l2, 'cyl', [0, 0, 0], [r * 2.0, 0.34, r * 2.0], soon > 0 ? SM.mix('#d8773e', '#ff3a2a', soon) : COPPERY, { m: 'metal' });
          pen.part(l2, 'cyl', [0, 0.16, 0], [r * 1.2, 0.16, r * 1.2], BRASS, { m: 'metal' });
          for (k = 0; k < 6; k++) {
            var v = mod(t * (0.8 + soon * 2) + k / 6, 1), q = k * 1.05;
            pen.part(f, 'sph', [Math.cos(q) * r * (1.0 + v * 0.4), 0.3 + v * (1.6 + soon * 3), Math.sin(q) * r * (1.0 + v * 0.4)], [0.5 + v, 0.5 + v, 0.5 + v], '#fff0ea',
                     { a: (1 - v) * (0.35 + soon * 0.4) });
          }
        }
        var n = Math.floor((t + (s.ph || 0)) / s.period);
        if (blow >= 0 && m.st.blow !== n) { m.st.blow = n; play(ctx, 'ss_loom_whistle', f.p, 0.7); }
      },
      heard: function (m, e, msg, ctx) { if (e === 'spout' && msg.me) play(ctx, 'sm_whoosh', SM.where(ctx, msg), 0.8); return true; }
    });
    var COPPERY = '#d8773e';

    /* The shuttle: a boat of boxwood with steel at both ends, the red thread on
       its bobbin let into the deck -- as big as a ferry. */
    SM.look('loom_shuttle', {
      draw: function (pen, m, t, ctx) {
        var s = m.s, f = SM.frame(m, 0, t), c = s.c, before = SM.pose(m, 0, t - 0.05), v = before ? (f.p[2] - before[2]) / 0.05 : 0, fast = Math.abs(v) / 60;
        var lies = Math.abs(v) < 0.5;
        // the deck: planks, the shape of it stepped in to the ends
        s.body.forEach(function (b, i) {
          box(pen, f, b[0], (b[4] + b[5]) / 2 - 0.05, b[1], b[2], b[5] - b[4] - 0.1, b[3], i ? WALNUT_L : BEECH_L);
        });
        for (var k = 0; k < 6; k++) {
          var x = (k - 2.5) * 2.83;
          if (k > 1 && k < 4) {
            for (var e2 = -1; e2 <= 1; e2 += 2) box(pen, f, x, -0.04, e2 * 12.4, 2.7, 0.1, 5.0, k % 2 ? BEECH : BEECH_L, { st: 1 });
          } else box(pen, f, x, -0.04, 0, 2.7, 0.1, 29.8, k % 2 ? BEECH : BEECH_L, { st: 1 });
        }
        box(pen, f, 0, -0.12, 0, 5.6, 0.16, 19.6, WALNUT_D);
        // the quill in its slot, giving out thread
        var g = child(f, [0, -1.45, 0], 0, 0, f.p[2] * 0.35);
        pen.part(g, 'cyl', [0, 0, 0], [3.0, 16.6, 3.0], MADDER, { rx: H });
        for (k = 0; k < 8; k++) pen.part(g, 'cyl', [0, 0, -7 + k * 2], [3.16, 0.7, 3.16], k % 2 ? RED : '#ff7a6a', { rx: H });
        for (var e = -1; e <= 1; e += 2) {
          box(pen, f, e * 8.62, -0.7, 0, 0.3, 1.0, 30, MADDER);
          box(pen, f, e * 8.7, -1.5, 0, 0.3, 0.4, 30, BRASS, { m: 'metal' });
          box(pen, f, 0, 0.02, e * 14.7, 16.6, 0.1, 0.5, SAFFRON);
          pen.part(f, 'cone', [0, -0.9, e * 26.4], [3.2, 5.0, 1.9], STEEL, { rx: e * H, m: 'metal' });
          box(pen, f, 0, -0.9, e * 23.6, 3.6, 1.7, 0.8, BRASS, { m: 'metal' });
          // the way to go aboard is lit while it lies
          box(pen, f, e * 8.1, 0.05, 0, 0.7, 0.08, 24, lies ? '#8affc0' : '#ff5a3a', { m: 'neon', a: lies ? 0.95 : 0.6 });
        }
        for (k = 0; k < 4; k++) pen.part(f, 'cyl', [(k % 2 - 0.5) * 11, -2.2, (k > 1 ? 1 : -1) * 8], [1.8, 2.4, 1.8], IRON, { rz: H, m: 'metal' });
        if (fast > 0.25) {
          var back = v > 0 ? -1 : 1;
          for (k = 0; k < 7; k++) {
            box(pen, f, (hash(k * 3.3) - 0.5) * 15, 0.6 + hash(k * 7.1) * 5, back * (20 + hash(k * 5.7) * 14), 0.16, 0.16, 12 * fast, '#ffffff', { m: 'neon', a: 0.35 * fast });
          }
        }
        if (!lies && m.st.lay) { play(ctx, 'ss_loom_shuttle', f.p, 0.9); }
        if (lies && m.st.lay === false) { play(ctx, 'ss_loom_catch', f.p, 0.8); }
        m.st.lay = lies;
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride' && msg.me) { play(ctx, 'sm_board', SM.where(ctx, msg), 0.6); return true; } return false; }
    });

    /* The buttons: four of them, no two alike, threaded on. */
    SM.look('loom_button', {
      draw: function (pen, m, t) {
        var s = m.s, f = SM.frame(m, 0, t), c = s.c, u = s.along, D = 10, k;
        pen.part(f, 'cyl', [0, -0.6, 0], [D, 1.2, D], c[0], { st: 1 });
        pen.part(f, 'cyl', [0, -0.5, 0], [D + 0.7, 0.9, D + 0.7], c[1]);
        pen.part(f, 'torus', [0, 0.02, 0], [D * 0.98, 0.7, D * 0.98], c[1]);
        pen.part(f, 'cyl', [0, 0.02, 0], [D * 0.52, 0.06, D * 0.52], c[1]);
        var ox = -u[1] * 1.5, oz = u[0] * 1.5, holes = s.holes === 2 ? [[1, 0], [-1, 0]] : [[1, 0.9], [-1, 0.9], [1, -0.9], [-1, -0.9]];
        for (k = 0; k < holes.length; k++) {
          var hx = ox * holes[k][0] + u[0] * holes[k][1] * 1.4, hz = oz * holes[k][0] + u[1] * holes[k][1] * 1.4;
          pen.part(f, 'cyl', [hx, 0.06, hz], [1.5, 0.06, 1.5], '#2a1a24');
        }
        // the threads it slides on, up through one hole and down the next
        var yaw = Math.atan2(u[0], u[1]);
        for (k = -1; k <= 1; k += 2) {
          box(pen, child(f, [ox * k, 0.24, oz * k], 0, yaw, 0), 0, 0, 0, 0.5, 0.3, s.holes === 2 ? 1.2 : 2.8, k < 0 ? RED : LINEN);
        }
        // a run of light round the rim when it is where you get on or off
        var before = SM.pose(m, 0, t - 0.05), still = before && Math.abs(before[0] - f.p[0]) + Math.abs(before[2] - f.p[2]) < 0.02;
        for (k = 0; k < 10; k++) {
          var a = k / 10 * TAU + t;
          pen.part(f, 'sph', [Math.cos(a) * 5.3, -0.4, Math.sin(a) * 5.3], [0.6, 0.6, 0.6], still ? '#8affc0' : '#ffe08a', { m: 'neon', a: still ? 1 : 0.5 });
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'ride') { play(ctx, 'ss_loom_button', SM.where(ctx, msg), msg.me ? 0.8 : 0.35); return true; } return false; }
    });

    /* A loose strip of the tapestry: knitted, and creeping upward; one that
       comes unpicked now and then hangs in loops until it is knitted again. */
    SM.look('loom_strip', {
      draw: function (pen, m, t) {
        var s = m.s, c = s.c, h = s.y1 - s.p[1], def = SM.KINDS.climb, on = def.holds(m, t), yaw = Math.atan2(s.n[0], s.n[1]), period = s.period;
        var x = period ? phase(t, period, s.ph) : 0, last = period ? SM.p(m, 'on_for') : 1, going = period && on && x > last - 0.14, i, k;
        var f = frame([s.p[0] + s.n[0] * 0.14, s.p[1], s.p[2] + s.n[1] * 0.14], yaw, 1), w = s.w;
        // a flap over the top of it, and its two edges
        box(pen, f, 0, h + 0.05, -1.0, w + 0.4, 0.12, 2.4, c[0]);
        for (k = -1; k <= 1; k += 2) box(pen, f, k * (w / 2 - 0.2), h / 2, 0.1, 0.5, h, 0.3, on ? (going && Math.sin(t * 30) > 0 ? '#ff3a2a' : c[1]) : '#8a7a88', on ? { m: 'neon' } : null);
        if (on) {
          box(pen, f, 0, h / 2, 0, w - 0.8, h, 0.16, c[0]);
          var rows = Math.floor(h / 1.5), shift = mod(t * 5, 1.5);
          for (i = 0; i < rows; i++) {
            var y = i * 1.5 + shift + 0.2;
            if (y > h - 0.9) continue;
            for (k = 0; k < 3; k++) {
              for (var q = -1; q <= 1; q += 2) {
                pen.part(f, 'box', [(k - 1) * (w - 1) / 3 + q * 0.42, y + 0.45, 0.14], [0.42, 1.25, 0.16], i % 2 ? c[1] : '#ffffff', { rz: -q * 0.52 });
              }
            }
          }
        } else {
          for (i = 0; i < 7; i++) {
            var lx = (i - 3) * (w - 1) / 7, prev = point(f, [lx, h, 0.1]);
            for (k = 1; k <= 5; k++) {
              var nxt = point(f, [lx + Math.sin(k * 2 + t * 3 + i) * 0.7, h - k * h / 5.4, 0.3 + Math.sin(k + t * 2 + i) * 0.3]);
              pen.rod(prev, nxt, 0.16, i % 2 ? c[0] : c[1], null, 'box');
              prev = nxt;
            }
          }
        }
      },
      heard: function (m, e, msg, ctx) { if (e === 'climb') { play(ctx, 'ss_loom_zip', SM.where(ctx, msg), msg.me ? 0.8 : 0.35); return true; } return false; }
    });
  }

  // ================================================================= rigs
  if (Rigs) {
    var R = Rigs;

    // ------------------------------------------------------- the start, the fleece
    /* The tag on the red thread's bobbin.  It says whose it is. */
    R.register('loom_tag', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, spec.yaw || 0, 1), sway = Math.sin(t * 1.3) * 0.12;
          var g = child(f, [0, 0, 0], Math.sin(t * 0.9) * 0.06, sway, Math.sin(t * 1.1) * 0.07);
          pen.rod([spec.p[0] + 2.2, spec.p[1] + 0.8, spec.p[2] + 3.0], point(g, [0, -0.3, 0]), 0.2, RED, null, 'box');
          box(pen, g, 0, -2.9, 0, 4.6, 4.2, 0.24, '#fff6dc', { dec: 't~YOU~#fff6dc~#e0322c~1.1' });
          pen.part(child(g, [0, -2.9, -0.14], 0, PI, 0), 'box', [0, 0, 0], [4.5, 4.1, 0.06], '#fff6dc', { dec: 't~FOLLOW ME~#fff6dc~#2f49c4~1.1' });
          box(pen, g, 0, -0.6, 0, 2.2, 1.0, 0.24, '#fff6dc');
          pen.part(g, 'cyl', [0, -0.5, 0], [0.7, 0.3, 0.7], BRASS, { rx: H, m: 'metal' });
          var near = nearest(ctx, spec.p, 9, 9);
          if (near) for (var k = 0; k < 6; k++) {
            var u = mod(t * 0.7 + k / 6, 1);
            box(pen, g, Math.sin(k * 2.4) * 2.6 * u, -2.6 + u * 4, 0.6, 0.3, 0.3, 0.1, GOLD, { m: 'neon', a: 1 - u });
          }
        }
      };
    });

    /* A sheep, out of blocks: wool in lumps, a black face, four short legs. */
    function sheep(pen, f, o) {
      var gait = o.gait || 0, hop = o.hop || 0, wool = o.shorn ? '#ffd9c8' : WOOL, puff = o.shorn ? 0.82 : 1;
      box(pen, f, 0, 2.0, 0, 2.5 * puff, 1.9 * puff, 3.5 * puff, wool);
      if (!o.shorn) {
        for (var k = 0; k < 9; k++) {
          box(pen, f, (k % 3 - 1) * 0.86, 2.95 + (k % 2) * 0.12, (Math.floor(k / 3) - 1) * 1.15, 0.9, 0.5, 1.0, k % 2 ? '#fffaf2' : '#f6e2d2');
        }
        for (k = -1; k <= 1; k += 2) for (var j = -1; j <= 1; j++) box(pen, f, k * 1.32, 2.0 + (j ? 0 : 0.2), j * 1.1, 0.34, 1.1, 0.95, j ? '#fffaf2' : '#f6e2d2');
      }
      for (var i = 0; i < 4; i++) {
        var sx = i % 2 ? 0.75 : -0.75, sz = i < 2 ? 1.1 : -1.1, sw = Math.sin(gait + (i === 0 || i === 3 ? 0 : PI)) * 0.6 * (hop ? 0.2 : 1) + hop * (sz > 0 ? -0.9 : 0.9);
        var leg = child(f, [sx, 1.25, sz], sw, 0, 0);
        box(pen, leg, 0, -0.55, 0, 0.48, 1.2, 0.48, INK);
      }
      var h = child(f, [0, 2.6 + (o.nod || 0), 1.9], (o.nod || 0) * -0.4 + (o.down || 0), o.look || 0, 0);
      box(pen, h, 0, 0.1, 0.4, 1.0, 1.1, 1.3, INK);
      box(pen, h, 0, 0.75, 0, 1.15, 0.55, 0.9, wool);
      for (k = -1; k <= 1; k += 2) {
        box(pen, h, k * 0.8, 0.35, 0.1, 0.7, 0.26, 0.4, INK, { rz: k * 0.3 });
        box(pen, h, k * 0.32, 0.3, 1.06, 0.26, o.shut ? 0.07 : 0.28, 0.06, '#ffffff');
        if (!o.shut) box(pen, h, k * 0.32, 0.28, 1.1, 0.12, 0.14, 0.06, '#1a1a1a');
      }
      box(pen, f, 0, 2.3, -1.95, 0.5, 0.7, 0.4, wool);
    }

    /* The flock, going round and round over a hurdle.  One is already asleep. */
    R.register('loom_flock', function (spec) {
      var n = spec.n || 6, RX = 6.0, RZ = 8.6;
      return {
        radius: 40, blocks: true,
        draw: function (pen, t) {
          var base = frame(spec.p, 0, 1);
          for (var i = 0; i < n; i++) {
            var a = mod(t * 0.32 + i / n * TAU, TAU), x = Math.cos(a) * RX, z = Math.sin(a) * RZ;
            var da = Math.abs(a - PI) < PI ? a - PI : 0, up = Math.max(0, 1 - Math.abs(da) / 0.34), hop = up * (2 - up);
            var yaw = Math.atan2(-Math.sin(a) * RX, Math.cos(a) * RZ);
            var f = child(base, [x, hop * 3.4, z], 0, yaw, 0, 0.86);
            sheep(pen, f, { gait: t * 9 + i, hop: up > 0 ? up * (da < 0 ? 1 : -0.4) : 0, nod: Math.sin(t * 9 + i) * 0.08, look: Math.sin(t + i) * 0.2 });
          }
          // the hurdle
          for (var k = 0; k < 3; k++) box(pen, base, -RX, 0.8 + k * 0.7, 0, 0.28, 0.3, 5.2, k % 2 ? BEECH : BEECH_L);
          for (k = -1; k <= 1; k++) box(pen, base, -RX, 1.2, k * 2.4, 0.44, 2.5, 0.44, WALNUT_L);
          // the sleeper, and what it is dreaming of
          var s = child(base, [0.6, 0, 1.0], 0, 2.2, 0, 0.95), br = Math.sin(t * 1.4) * 0.05;
          box(pen, s, 0, 1.0 + br, 0, 2.6, 1.9 + br * 2, 3.5, WOOL);
          box(pen, s, 0, 0.75, 2.2, 1.0, 1.0, 1.2, INK);
          box(pen, s, 0, 1.35, 1.9, 1.15, 0.5, 0.8, WOOL);
          for (k = 0; k < 3; k++) {
            var u = mod(t * 0.35 + k / 3, 1), z0 = 0.35 + u * 0.7, g = child(s, [0.8 + u * 1.6, 2.2 + u * 4, 2.2], 0, 0, 0.2);
            box(pen, g, 0, z0, 0, z0 * 1.6, z0 * 0.3, 0.1, '#ffffff', { a: 1 - u });
            box(pen, g, 0, -z0, 0, z0 * 1.6, z0 * 0.3, 0.1, '#ffffff', { a: 1 - u });
            box(pen, g, 0, 0, 0, z0 * 0.34, z0 * 2.2, 0.1, '#ffffff', { a: 1 - u, rz: -0.75 });
          }
        }
      };
    });

    /* How many have gone over: it counts, and has been counting for some time. */
    var SEG = [[0, 1, 1], [1, 0.5, 0], [1, -0.5, 0], [0, -1, 1], [-1, -0.5, 0], [-1, 0.5, 0], [0, 0, 1]];
    var DIGIT = ['1111110', '0110000', '1101101', '1111001', '0110011', '1011011', '1011111', '1110000', '1111111', '1111011'];
    R.register('loom_counter', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), n = Math.floor(t * 0.32 / (TAU / 6)) % 10000;
          for (var q = -1; q <= 1; q += 2) box(pen, f, q * 3.4, 2.4, -0.3, 0.6, 4.8, 0.6, WALNUT);
          box(pen, f, 0, 5.0, 0, 8.4, 4.2, 0.6, WALNUT_L);
          box(pen, f, 0, 5.9, 0.34, 7.6, 1.2, 0.1, LINEN, { dec: 't~SHEEP SO FAR~#f6ead0~#a81f22~6.3' });
          box(pen, f, 0, 4.2, 0.34, 7.4, 2.0, 0.1, INK);
          for (var d = 0; d < 4; d++) {
            var c = DIGIT[Math.floor(n / Math.pow(10, 3 - d)) % 10];
            for (var s = 0; s < 7; s++) {
              if (c[s] !== '1') continue;
              box(pen, f, (d - 1.5) * 1.7 + SEG[s][0] * 0.45, 4.2 + SEG[s][1] * 0.72, 0.44, SEG[s][2] ? 0.84 : 0.2, SEG[s][2] ? 0.2 : 0.66, 0.08, '#ffd75a', { m: 'neon' });
            }
          }
        }
      };
    });

    /* The shearer at it, the fleece going off up into the sky in puffs. */
    R.register('loom_shearer', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), M = global.Mannequin;
          pen.blocks = true;
          sheep(pen, child(f, [0, 0, 2.9], 0, H, 0, 0.95), { shorn: Math.sin(t * 0.2) > 0, nod: Math.sin(t * 2) * 0.05, look: Math.sin(t * 0.8) * 0.5, shut: Math.sin(t * 1.1) > 0.6 });
          pen.blocks = false;
          if (M) {
            var snip = Math.sin(t * 8);
            person(pen, f, { t: t, lean: 0.5, nod: 0.2, aimR: [-0.5 + Math.sin(t * 1.3) * 0.5, 0.6, 2.0], aimL: [0.8, 0.7, 1.7], ll: -0.2, rl: 0.2, hat: 'straw', kit: ['apron'] });
            var h = child(f, [-0.5 + Math.sin(t * 1.3) * 0.5, 2.5, 2.3], 0, 0, 0);
            for (var q = -1; q <= 1; q += 2) box(pen, h, q * 0.16, 0, 0.5, 0.12, 0.2, 1.4, STEEL, { ry: q * (0.18 + snip * 0.14), m: 'metal' });
          }
          for (var k = 0; k < 9; k++) {
            var u = mod(t * 0.11 + k / 9, 1), s = 1.2 + u * 7;
            pen.part(frame([spec.p[0] - 2 + Math.sin(u * 5 + k) * 3 * u, spec.p[1] + 3 + u * 74, spec.p[2] - u * 30], 0, 1), 'sph', [0, 0, 0], [s * 1.3, s, s * 1.2], k % 2 ? WOOL : '#ffffff', { a: u > 0.8 ? (1 - u) * 5 : 1 });
          }
        }
      };
    });

    // ----------------------------------------------------------- the yard
    R.register('loom_crane', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t) {
          var drop = 5 + (spec.drop || 10) * (0.5 + 0.5 * Math.sin(t * 0.3)), a = Math.sin(t * 0.8) * 0.06, f = child(frame(spec.p, 0, 1), [0, 0, 0], a, 0, a * 0.6);
          pen.part(f, 'cyl', [0, 0.2, 0], [2.2, 0.7, 2.2], BRASS, { rz: H, m: 'metal' });
          box(pen, f, 0, -drop / 2, 0, 0.24, drop, 0.24, LINEN);
          pen.part(f, 'torus', [0, -drop - 0.5, 0], [1.6, 0.5, 1.6], IRON, { rx: H, m: 'metal' });
          var g = child(f, [0, -drop - 1.2, 0], 0, t * 0.3, 0), cs = [MADDER, WELD, TEAL];
          for (var k = 0; k < 3; k++) {
            var q = k / 3 * TAU, s = child(g, [Math.cos(q) * 1.6, -2.6, Math.sin(q) * 1.6], 0, 0, 0);
            pen.rod(point(g, [0, 0.4, 0]), point(s, [0, 1.7, 0]), 0.14, LINEN, null, 'box');
            pen.part(s, 'cyl', [0, 0, 0], [2.0, 2.6, 2.0], cs[k]);
            pen.part(s, 'cyl', [0, 1.5, 0], [2.7, 0.5, 2.7], BEECH_L);
            pen.part(s, 'cyl', [0, -1.5, 0], [2.7, 0.5, 2.7], BEECH_L);
          }
        }
      };
    });

    /* The hands: whoever works here, at whatever they are at. */
    R.register('loom_hands', function (spec) {
      var job = spec.job || 'wave', seed = spec.seed || 0, cheer = -9;
      return {
        radius: 40,
        event: function (kind, msg) { if (kind === 'cp') cheer = R.clock(); },
        draw: function (pen, t, ctx) {
          var M = global.Mannequin, F = global.SkySprintFolk;
          if (!M || !F) return;
          var fast = twistOn(ctx) ? 1.7 : 1, f = frame(spec.p, spec.yaw || 0, 1), o = M.merge(M.idle(t, seed), { t: t }), k;
          if (job === 'cart') {
            // a barrow of balls, there and back
            var u = mod(t * 0.07 * fast, 2), go = u < 1 ? u : 2 - u, g = child(f, [0, 0, go * 7 - 3.5], 0, u < 1 ? 0 : PI, 0);
            person(pen, g, M.merge(M.walk(t * 6 * fast, 0.5), { t: t, aimL: [0.8, 0.3, 1.5], aimR: [-0.8, 0.3, 1.5], lean: 0.12, hat: 'cap' }));
            box(pen, g, 0, 1.6, 3.6, 2.4, 0.9, 3.0, WALNUT_L);
            for (k = -1; k <= 1; k += 2) box(pen, g, k * 0.8, 1.7, 1.7, 0.2, 0.2, 2.2, WALNUT);
            pen.part(child(g, [0, 0.8, 4.8], (u < 1 ? 1 : -1) * go * 9, 0, 0), 'cyl', [0, 0, 0], [1.6, 0.4, 1.6], IRON, { rz: H });
            [[MADDER, -0.5, 3.0], [WELD, 0.5, 3.4], [TEAL, -0.1, 4.2]].forEach(function (q) { pen.part(g, 'sph', [q[1], 2.4, q[2]], [1.4, 1.4, 1.4], q[0]); });
            return;
          }
          if (job === 'carry') {
            person(pen, f, M.merge(o, { aimL: [0.7, 0.9, 1.4], aimR: [-0.7, 0.9, 1.4], hat: 'cap', kit: ['apron'] }));
            for (k = 0; k < 4; k++) pen.part(f, 'cyl', [Math.sin(t * 2 + k) * 0.05 * k, 3.0 + k * 1.0, 1.7], [1.5, 0.9, 1.5], [ROSE, WELD, LEAF, INDIGO][k]);
            return;
          }
          if (job === 'stir' || job === 'stir2') {
            // leaning on a long paddle, round and round
            var a = t * 1.1 * fast, px = Math.cos(a) * 0.8, pz = 2.4 + Math.sin(a) * 0.7;
            person(pen, f, M.merge(o, { aimL: [px * 0.5 + 0.2, 1.4, 1.5], aimR: [px * 0.5 - 0.2, 0.9, 1.6], lean: 0.12, twist: px * 0.2, hat: 'straw', kit: ['apron'] }));
            pen.rod(point(f, [px * 0.4, 4.6, 1.2]), point(f, [px * 2.2, -0.6, pz + 1.6]), 0.3, BEECH, null, 'box');
            return;
          }
          if (job === 'wind') {
            var w = t * 5 * fast;
            person(pen, f, M.merge(o, { aimR: [-0.6 + Math.cos(w) * 0.5, 1.6 + Math.sin(w) * 0.5, 1.7], aimL: [0.6, 1.8, 1.7], hat: 'cap' }));
            return;
          }
          if (job === 'punch') {
            var b = Math.max(0, Math.sin(t * 4 * fast));
            person(pen, f, M.merge(o, { aimR: [-0.6, 1.0 - b * 0.5, 1.8], aimL: [0.8, 0.7, 1.8], lean: 0.1 + b * 0.05, nod: 0.25, kit: ['tie'] }));
            return;
          }
          if (job === 'lever') {
            var on = twistOn(ctx);
            person(pen, f, on ? M.merge(o, { aimR: [-0.3, 0.2, 2.0], aimL: [0.3, 0.2, 2.0], lean: 0.4, ll: -0.3, rl: 0.4, hat: 'cap', kit: ['vest'] })
                              : M.merge(o, { aimR: [-0.3, 2.0, 1.6], hat: 'cap', kit: ['vest'] }));
            return;
          }
          // waving everybody on, wilder when somebody has just got somewhere
          var near = nearest(ctx, spec.p, 26, 16), up = near || t - cheer < 3;
          if (near) o = M.merge(o, {});
          person(pen, f, M.merge(up ? M.cheer(t, seed) : o, up ? {} : M.wave(t + seed, 1), { t: t, hat: seed % 2 ? 'cap' : 'straw', kit: seed % 3 ? [] : ['scarf'] }));
        }
      };
    });

    // --------------------------------------------------- the spinning wheel
    R.register('loom_wheel', function (spec) {
      var RAD = spec.r || 26, n = spec.n || 12, clack = null;
      return {
        radius: RAD + 60,
        draw: function (pen, t, ctx) {
          var it = one(ctx, t, spec.mid), a = 0, k, e;
          if (it) a = it.def.place(it.m, 0, it.t) / it.m.len * TAU;
          var step = Math.floor(a / TAU * n + 0.5);
          if (clack !== null && step !== clack) play(ctx, 'ss_loom_clack', spec.p, 0.8);
          clack = step;
          var hub = child(frame(spec.p, 0, 1), [0, 0, 0], 0, 0, a);
          for (e = -1; e <= 1; e += 2) {
            var f = child(hub, [0, 0, e * 5.9], 0, 0, 0), m = 36;
            for (k = 0; k < m; k++) {
              var th = (k + 0.5) / m * TAU, seg = child(f, [Math.cos(th) * RAD, Math.sin(th) * RAD, 0], 0, 0, th);
              box(pen, seg, 0, 0, 0, 1.7, TAU * RAD / m + 0.12, 1.0, k % 3 ? WALNUT_L : MADDER);
              box(pen, seg, 1.0, 0, 0, 0.5, TAU * RAD / m + 0.1, 1.3, BRASS, { m: 'metal' });
            }
            for (k = 0; k < n; k++) {
              var sp = child(f, [0, 0, 0], 0, 0, k / n * TAU + PI / n);
              box(pen, sp, RAD / 2, 0, 0, RAD - 1.6, 0.8, 0.8, WALNUT);
              box(pen, sp, RAD * 0.34, 0, 0, 2.6, 1.6, 1.4, WALNUT_L);
              box(pen, sp, RAD * 0.62, 0, 0, 1.4, 1.8, 1.6, BRASS, { m: 'metal' });
              box(pen, sp, RAD * 0.78, 0, 0, 2.0, 1.3, 1.2, MADDER);
            }
            pen.part(f, 'cyl', [0, 0, 0], [8.4, 1.8, 8.4], WALNUT, { rx: H });
            pen.part(f, 'cyl', [0, 0, e * 0.6], [5.4, 1.4, 5.4], BRASS, { rx: H, m: 'metal' });
          }
          // the band that drives the flyer: round the near rim and up to the whorl
          var whorl = [spec.p[0] - 21.4, spec.p[1] + 29.1, spec.p[2] - 11.4], top = [spec.p[0] - 6, spec.p[1] + RAD - 0.4, spec.p[2] - 6.6], low = [spec.p[0] - RAD + 0.6, spec.p[1] + 4, spec.p[2] - 6.6];
          pen.rod(top, whorl, 0.4, RED, null, 'box');
          pen.rod(low, whorl, 0.4, RED, null, 'box');
          // the footman: a rod from the crank to the treadle under the bench
          var crank = point(hub, [3.2, 0, 7.4]);
          pen.rod(crank, [spec.p[0] + 2, spec.p[1] - 22, spec.p[2] + 9.4], 0.6, STEEL, { m: 'metal' }, 'box');
          pen.part(frame(crank, 0, 1), 'cyl', [0, 0, 0], [1.8, 1.4, 1.8], BRASS, { rx: H, m: 'metal' });
        }
      };
    });

    /* The flyer: arms whirling round the bobbin between the maidens, drawing the
       clouds out into yarn. */
    R.register('loom_flyer', function (spec) {
      var len = spec.len || 14, turn = 0, last = null;
      return {
        radius: 120,
        draw: function (pen, t, ctx) {
          var dt = last === null ? 0 : clamp(t - last, 0, 0.1);
          last = t;
          turn += dt * (twistOn(ctx) ? 16 : 9);
          var f = frame(spec.p, 0, 1), g = child(f, [0, 0, 0], turn, 0, 0), k;
          pen.part(f, 'cyl', [0, 0, 0], [0.7, len, 0.7], STEEL, { rz: H, m: 'metal' });
          pen.part(g, 'cyl', [1.0, 0, 0], [3.6, 6.0, 3.6], RED, { rz: H });
          pen.part(g, 'cyl', [-2.4, 0, 0], [4.6, 0.6, 4.6], BEECH_L, { rz: H });
          pen.part(g, 'cyl', [4.4, 0, 0], [4.6, 0.6, 4.6], BEECH_L, { rz: H });
          pen.part(g, 'cyl', [6.0, 0, 0], [3.0, 1.2, 3.0], WALNUT, { rz: H });
          for (var e = -1; e <= 1; e += 2) {
            box(pen, g, 0.4, e * 3.1, 0, 9.0, 0.6, 0.9, WALNUT);
            box(pen, g, -4.4, e * 1.6, 0, 0.8, 3.4, 0.9, WALNUT);
            for (k = 0; k < 6; k++) box(pen, g, -3 + k * 1.4, e * 3.6, 0, 0.16, 0.6, 0.16, BRASS, { m: 'metal' });
          }
          // wool coming down out of the sky, thinner and thinner, into the end of it
          var from = [spec.p[0] - 34, spec.p[1] + 74, spec.p[2] - 30], to = point(f, [-len / 2 - 0.6, 0, 0]);
          for (k = 0; k < 26; k++) {
            var u = mod(k / 26 + t * 0.05, 1), s = 0.35 + Math.pow(1 - u, 2.2) * 17, tw = u * 14 - t * 2, off = (1 - u) * (1 - u) * 5;
            pen.part(frame([lerp(from[0], to[0], u) + Math.cos(tw) * off, lerp(from[1], to[1], Math.pow(u, 0.9)), lerp(from[2], to[2], u) + Math.sin(tw) * off], tw, 1),
                     'sph', [0, 0, 0], [s * 1.25, s * 0.8, s], k % 3 ? WOOL : '#ffe0d0', { a: u < 0.1 ? u * 10 : 1 });
          }
          pen.rod([lerp(from[0], to[0], 0.7), lerp(from[1], to[1], Math.pow(0.7, 0.9)), lerp(from[2], to[2], 0.7)], to, 0.34, WOOL, null, 'box');
        }
      };
    });

    // ------------------------------------------------------- the dye house
    R.register('loom_smoke', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 80,
        draw: function (pen, t) {
          for (var k = 0; k < 9; k++) {
            var u = mod(t * 0.09 + k / 9 + hash(seed), 1), s = 2.4 + u * 11;
            pen.part(frame([spec.p[0] - u * u * 34 + Math.sin(u * 7 + k) * 2, spec.p[1] + u * 38, spec.p[2] + Math.cos(u * 6 + k + seed) * 3], 0, 1), 'sph', [0, 0, 0],
                     [s * 1.2, s, s * 1.1], SMK(spec.c, u), { a: (1 - u) * 0.72 });
          }
        }
      };
    });
    function SMK(c, u) { return SM ? SM.mix(c, '#ffffff', 0.25 + u * 0.6) : c; }

    /* The dye itself: slicks sliding over it, bubbles coming up and going. */
    R.register('loom_dye', function (spec) {
      var w = spec.w || 20, d = spec.d || 20, n = spec.n || 16;
      return {
        radius: Math.max(w, d),
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), k;
          for (k = 0; k < n; k++) {
            var a = t * (0.05 + hash(k) * 0.05) + k * 2.4, x = (hash(k * 3.1) - 0.5) * (w - 6) + Math.sin(a * 2.3) * 2, z = (hash(k * 5.7) - 0.5) * (d - 6) + Math.cos(a * 1.9) * 2;
            if (spec.round && Math.hypot(x, z) > w * 0.5) continue;
            pen.part(f, 'cyl', [x, 0.04 + (k % 5) * 0.012, z], [3 + hash(k * 7) * 6, 0.03, 1.6 + hash(k * 11) * 3], k % 3 ? spec.c : spec.hi, { ry: a, a: 0.55 });
          }
          for (k = 0; k < n * 0.7; k++) {
            var u = mod(t * (0.4 + hash(k * 2.2) * 0.4) + hash(k * 9.1), 1), s = 0.4 + u * 1.3;
            var bx = (hash(k * 4.3 + Math.floor(t * (0.4 + hash(k * 2.2) * 0.4) + hash(k * 9.1))) - 0.5) * (w - 3), bz = (hash(k * 6.1) - 0.5) * (d - 3);
            if (spec.round && Math.hypot(bx, bz) > w * 0.5) continue;
            pen.part(f, 'sph', [bx, 0.05, bz], [s, s * 0.7, s], spec.hi, { a: u > 0.85 ? (1 - u) * 6 : 0.85, m: 'glass' });
          }
        }
      };
    });

    /* Skeins on a rack over a vat: down white, up coloured. */
    R.register('loom_dip', function (spec) {
      var seed = spec.seed || 0;
      return {
        radius: 30,
        draw: function (pen, t, ctx) {
          var top = spec.top - spec.p[1], u = mod(t * (twistOn(ctx) ? 0.16 : 0.09) + seed, 1), dip = u < 0.3 ? smooth(u / 0.3) : (u < 0.55 ? 1 : (u < 0.8 ? 1 - smooth((u - 0.55) / 0.25) : 0));
          var y = top - 1.6 - dip * (top - 4.2), f = frame([spec.p[0], spec.p[1] + y, spec.p[2]], 0.4 + u * 0.3, 1), wet = u > 0.4;
          for (var k = 0; k < 2; k++) box(pen, f, k ? -4.6 : 4.6, (top - y) / 2, 0, 0.24, top - y, 0.24, LINEN);
          box(pen, f, 0, 0, 0, 11, 0.7, 0.7, WALNUT);
          for (k = 0; k < 5; k++) {
            var g = child(f, [(k - 2) * 2.1, -0.3, 0], Math.sin(t * 1.4 + k) * 0.06, 0, 0);
            for (var j = 0; j < 3; j++) box(pen, g, (j - 1) * 0.5, -1.9, 0, 0.46, 3.6, 0.9, wet ? (j % 2 ? spec.c : SMK(spec.c, 0.1)) : (j % 2 ? '#fffaf0' : LINEN_D));
            if (wet && u > 0.62) {
              var v = mod(t * 1.2 + k * 0.3, 1);
              box(pen, g, 0, -3.8 - v * v * Math.max(0, y - 3), 0, 0.2, 0.5, 0.2, spec.c, { a: 1 - (u - 0.62) * 2 });
            }
          }
        }
      };
    });

    /* A length of wet cloth across the way, in strips that swing aside for
       whoever comes through. */
    R.register('loom_curtain', function (spec) {
      var w = spec.w || 14, h = spec.h || 11, n = 11, push = [], k;
      for (k = 0; k < n; k++) push.push(0);
      return {
        radius: 30,
        update: function (dt, t, ctx) {
          var list = ctx && ctx.players ? ctx.players() : [];
          for (var i = 0; i < n; i++) {
            var x = spec.p[0] + (i - (n - 1) / 2) * w / n, want = 0;
            for (var j = 0; j < list.length; j++) {
              var q = list[j].pos;
              if (!q || q[1] > spec.p[1] || q[1] < spec.p[1] - h - 4) continue;
              var dx = Math.abs(q[0] - x), dz = spec.p[2] - q[2];
              if (dx < 2.6 && Math.abs(dz) < 3.4) want = (dz >= 0 ? 1 : -1) * (1 - Math.abs(dz) / 3.4) * 1.1 * (1 - dx / 3.4);
            }
            push[i] = R.approach(push[i], want, want ? 14 : 3, dt);
          }
        },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), dark = SMK(spec.c, -0.1), sd = spec.seed || 0;
          for (var i = 0; i < n; i++) {
            var x = (i - (n - 1) / 2) * w / n, sw = Math.sin(t * 1.1 + i * 0.5 + sd * 3) * 0.05 + push[i];
            var a = child(f, [x, 0, 0], -sw * 0.7, 0, 0), b = child(a, [0, -h / 2, 0], -sw * 0.5 + Math.sin(t * 1.6 + i * 0.7) * 0.05, 0, 0);
            box(pen, a, 0, -h / 4, 0, w / n + 0.04, h / 2, 0.18, i % 2 ? spec.c : dark);
            box(pen, b, 0, -h / 4, 0, w / n + 0.04, h / 2, 0.18, i % 2 ? spec.c : dark);
            box(pen, b, 0, -h / 2 + 0.7, 0.02, w / n + 0.05, 0.6, 0.2, '#ffffff');
            if (i % 3 === 0) box(pen, a, 0, 0.1, 0, 0.3, 0.9, 0.5, BEECH);
          }
          for (var k = 0; k < 5; k++) {
            var u = mod(t * 0.8 + hash(k + sd), 1);
            box(pen, f, (hash(k * 5 + sd) - 0.5) * w, -h - u * u * 0.6, 0, 0.18, 0.4, 0.18, spec.c, { a: 1 - u });
          }
        }
      };
    });

    /* The odd ones, on a line of their own.  One jumper has three arms. */
    R.register('loom_washing', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var f = frame(spec.p, spec.yaw || 0, 1), L = spec.len || 30, k;
          var hang = function (x) { return child(f, [x, -0.1, 0], Math.sin(t * 1.2 + x) * 0.08, 0, Math.sin(t * 0.9 + x) * 0.03); };
          var j = hang(-L * 0.18);                 // the jumper
          box(pen, j, 0, -3.0, 0, 4.4, 4.8, 0.7, MADDER, { dec: 'loom_jumper' });
          box(pen, j, 0, -0.5, 0, 1.8, 0.7, 0.8, LINEN);
          box(pen, j, 0, -5.6, 0, 4.4, 0.7, 0.76, LINEN);
          [[-1, -3.0, -1.6, 0.5], [1, 3.0, -1.6, -0.5]].forEach(function (a) {
            pen.part(j, 'box', [a[1], a[2] - 0.9, 0], [1.4, 4.6, 0.6], MADDER, { rz: a[3] * -1.0 });
            pen.part(j, 'box', [a[1] * 1.42, a[2] - 3.0, 0], [1.5, 0.8, 0.66], LINEN, { rz: a[3] * -1.0 });
          });
          pen.part(j, 'box', [0.2, -3.2, 1.6], [1.4, 1.4, 3.4], MADDER, { rx: 0.35 });       // (the other one)
          pen.part(j, 'box', [0.2, -3.9, 3.3], [1.5, 1.5, 0.8], LINEN, { rx: 0.35 });
          box(pen, j, -1.4, -6.6, 0.1, 2.4, 1.2, 0.1, '#fff6dc', { dec: 't~RETURNED~#fff6dc~#2a2028~2' });
          var s = [hang(L * 0.02), hang(L * 0.09)];
          for (k = 0; k < 2; k++) {
            box(pen, s[k], 0, -1.7, 0, 1.3, 3.2, 0.6, k ? TEAL : WELD);
            box(pen, s[k], 0, -3.4, 0.6, 1.3, 1.0, 1.9, k ? WELD : TEAL);
          }
          var l = hang(L * 0.24);                  // somebody's long johns
          box(pen, l, 0, -1.4, 0, 3.0, 2.4, 0.5, ROSE);
          for (k = -1; k <= 1; k += 2) box(pen, l, k * 0.85, -4.6, 0, 1.2, 4.6, 0.46, ROSE);
          var q = hang(L * 0.38);                  // and a vest for a mouse
          box(pen, q, 0, -0.6, 0, 0.8, 0.9, 0.2, '#ffffff');
        }
      };
    });

    R.register('loom_motes', function (spec) {
      var n = spec.n || 24;
      return {
        radius: 70,
        draw: function (pen, t) {
          if (!pen.near) return;
          for (var k = 0; k < n; k++) {
            var x = (hash(k * 1.3) - 0.5) * spec.w + Math.sin(t * 0.3 + k) * 2, y = (mod(hash(k * 2.9) + t * 0.012, 1) - 0.5) * spec.h, z = (hash(k * 4.7) - 0.5) * spec.d + Math.cos(t * 0.23 + k) * 2;
            box(pen, frame([spec.p[0] + x, spec.p[1] + y, spec.p[2] + z], t + k, 1), 0, 0, 0, 0.18, 0.18, 0.18, spec.c, { m: 'neon', a: 0.35 + 0.3 * Math.sin(t * 2 + k * 2) });
          }
        }
      };
    });

    /* Light running down the wet silk. */
    R.register('loom_silk', function (spec) {
      var pts = spec.path || [], cum = [0];
      for (var i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]));
      return {
        radius: 60,
        draw: function (pen, t) {
          if (!SM || pts.length < 2) return;
          var len = cum[cum.length - 1];
          for (var k = 0; k < 14; k++) {
            var s = mod(t * 15 + k * len / 14, len), a = SM.along(pts, cum, s), b = SM.along(pts, cum, Math.min(len, s + 3.4)), off = (hash(k * 3.7) - 0.5) * 5;
            var yaw = Math.atan2(b[0] - a[0], b[2] - a[2]), ox = Math.cos(yaw) * off, oz = -Math.sin(yaw) * off;
            pen.rod([a[0] + ox, a[1] - 0.18, a[2] + oz], [b[0] + ox, b[1] - 0.18, b[2] + oz], 0.26, '#ffffff', { a: 0.7 }, 'box');
          }
        }
      };
    });

    // ----------------------------------------------------- the creel, the warp
    /* The wall of bobbins, every one turning, and beads of light running down
       the threads from them into the loom. */
    R.register('loom_creel', function (spec) {
      var rows = spec.rows, cols = spec.cols, P = spec.pitch;
      return {
        radius: 130,
        draw: function (pen, t, ctx) {
          var fast = twistOn(ctx) ? 1.8 : 1, i, j;
          for (j = 0; j < cols; j++) {
            for (i = 0; i < rows; i++) {
              var f = child(frame([spec.p[0] + 2.4, spec.p[1] + i * P, spec.p[2] + j * P], 0, 1), [0, 0, 0], t * fast * (1.6 + hash(i * 7 + j) * 1.6), 0, 0);
              box(pen, f, 0, 0, 0, 0.14, 0.7, 5.6, (i + j) % 2 ? MADDER : WELD);
              box(pen, f, 0, 0, 0, 0.14, 5.6, 0.7, (i + j) % 2 ? MADDER : WELD);
            }
          }
          for (var k = 0; k < 40; k++) {
            i = Math.floor(hash(k * 3.1) * rows); j = Math.floor(hash(k * 7.3) * cols);
            var u = mod(t * 0.26 * fast + hash(k * 1.9), 1), z = spec.p[2] + j * P, uz = (j * P - 52) / 52;
            var a = [spec.p[0], spec.p[1] + i * P + 2.6, z], g = [spec.p[0] + 55.8, spec.p[1] + 12.4 + i * 2.6, spec.p[2] + 52 + uz * 27 + (uz > 0 ? 0.9 : -0.9)];
            var e = [spec.p[0] + 72.8, spec.p[1] - 3.9, spec.p[2] + 52 + (uz < 0 ? -1 : 1) * (7.4 + Math.abs(uz) * 14.6) + (i - 3) * 0.32];
            var q = u < 0.72 ? [a, g, u / 0.72] : [g, e, (u - 0.72) / 0.28];
            pen.part(frame([lerp(q[0][0], q[1][0], q[2]), lerp(q[0][1], q[1][1], q[2]), lerp(q[0][2], q[1][2], q[2])], 0, 1), 'box', [0, 0, 0], [0.9, 0.9, 0.9], twistOn(ctx) ? GOLD : '#fffbe6', { m: 'neon' });
          }
        }
      };
    });

    R.register('loom_beam', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t, ctx) {
          var it = null, a = -t * 0.62 * (twistOn(ctx) ? 1.5 : 1), f = child(frame(spec.p, 0, 1), [0, 0, 0], 0, 0, a), k, e;
          for (k = 0; k < 9; k++) {
            var g = child(f, [0, 0, 0], 0, 0, k / 9 * TAU);
            box(pen, g, 0, spec.r, 0, 0.6, 0.2, spec.len, k % 3 ? '#fff0c0' : RED, { a: 0.85 });
          }
          for (e = -1; e <= 1; e += 2) {
            var s = child(f, [0, 0, e * 28.2], 0, 0, 0);
            for (k = 0; k < 3; k++) box(pen, child(s, [0, 0, 0], 0, 0, k * PI / 3), 0, 0, 0, 1.6, spec.side * 1.8, 0.3, WALNUT);
            for (k = 0; k < 8; k++) box(pen, child(s, [0, 0, 0], 0, 0, k * PI / 4), 0, spec.side + 0.3, -e * 1.0, 1.6, 1.2, 1.2, BRASS, { m: 'metal' });
          }
        }
      };
    });

    /* The warp plays: whoever runs on it plucks what they step on, high in the
       middle, low at the edges. */
    R.register('loom_hum', function (spec) {
      var n = spec.n || 44, ring = [], last = {}, k;
      for (k = 0; k < n; k++) ring.push(-9);
      return {
        radius: 60,
        update: function (dt, t, ctx) {
          var list = ctx && ctx.players ? ctx.players() : [];
          for (var i = 0; i < list.length; i++) {
            var q = list[i].pos, id = list[i].id;
            if (!q || Math.abs(q[1] - spec.p[1]) > 0.5 || q[0] < spec.p[0] + spec.x0 || q[0] > spec.p[0] + spec.x1 || Math.abs(q[2] - spec.p[2]) > n / 2) { last[id] = null; continue; }
            var on = Math.round(q[2] - spec.p[2] + 21.5), was = last[id];
            if (!was || on !== was[0] || Math.abs(q[0] - was[1]) > 7) {
              last[id] = [on, q[0]];
              if (on >= 0 && on < n) { ring[on] = t; if (on > 0) ring[on - 1] = Math.max(ring[on - 1], t - 0.25); if (on < n - 1) ring[on + 1] = Math.max(ring[on + 1], t - 0.25); }
              play(ctx, 'ss_loom_pluck' + Math.floor(Math.abs(on - 21.5) / 22 * 7.99), q, list[i].me ? 0.9 : 0.4);
            }
          }
        },
        draw: function (pen, t, ctx) {
          var mid = spec.p[0] + (spec.x0 + spec.x1) / 2, L = spec.x1 - spec.x0, gold = twistOn(ctx), i;
          for (i = 0; i < n; i++) {
            var age = t - ring[i], z = spec.p[2] - 21.5 + i;
            if (age < 1.6) {
              var a = 1 - age / 1.6, wob = Math.sin(t * 46 + i) * 0.12 * a;
              box(pen, frame([mid, spec.p[1] + 0.05 + wob, z], 0, 1), 0, 0, 0, L, 0.1, 0.62, '#ffffff', { m: 'neon', a: 0.75 * a });
            }
          }
          for (i = 0; i < 26; i++) {
            var u = mod(t * (gold ? 0.55 : 0.3) + hash(i * 3.3), 1), zz = spec.p[2] - 21.5 + Math.floor(hash(i * 5.1) * n);
            box(pen, frame([spec.p[0] + spec.x0 + u * L, spec.p[1] + 0.06, zz], 0, 1), 0, 0, 0, gold ? 7 : 3.6, 0.1, 0.5, gold ? '#ffe27a' : '#fffbe6', { m: 'neon', a: 0.8 });
          }
        }
      };
    });

    // ------------------------------------------------------ the Weaver's hands
    /* One of the two hands the shuttle goes between: it opens as the shuttle
       comes, closes on the end of it, gives with it, and throws it back. */
    R.register('loom_grip', function (spec) {
      var side = spec.side, FINGERS = [[-7.6, 7.2, 5.6, 4.2, 3.4], [-2.6, 8.0, 6.6, 5.0, 3.7], [2.5, 7.8, 6.2, 4.8, 3.6], [7.4, 6.4, 5.0, 3.8, 3.1]];
      return {
        radius: 120,
        draw: function (pen, t, ctx) {
          var it = one(ctx, t, spec.mid), away = 0, left = false, k, j, e;
          if (it) {
            var at = it.def.place(it.m, 0, it.t) - (side < 0 ? 0 : it.m.len), b4 = it.def.place(it.m, 0, it.t - 0.05) - (side < 0 ? 0 : it.m.len);
            away = Math.abs(at);
            left = Math.abs(at) > Math.abs(b4) + 1e-4;
          }
          var shut = 1 - smooth((away - 1.5) / 11), give = away < 8 ? away * 0.85 : 6.8 * Math.exp(-(away - 8) / (left ? 9 : 14));
          if (away < 0.01) give = 0;
          var idle = Math.sin(t * 0.8 + side) * 0.7, f = child(frame([spec.p[0], spec.p[1], spec.p[2]], side > 0 ? PI : 0, 1), [0, idle * (1 - shut) + 1.2, give - 1.0 - (left ? 0 : 2.4 * (1 - shut))],
                                                              left && away < 30 ? 0.16 * (1 - away / 30) : 0, 0, Math.sin(t * 0.6 + side) * 0.03);
          // the palm, its heel, the knuckles
          box(pen, f, 0, 0.4, -6.0, 20.0, 15.0, 7.0, HAND);
          box(pen, f, 0, -1.0, -10.6, 15.6, 12.0, 4.6, HAND);
          box(pen, f, 0, 7.4, -6.4, 19.0, 2.6, 6.0, HAND_D);
          for (k = 0; k < 4; k++) {
            var q = FINGERS[k], o = 1 - shut, a = child(f, [q[0], 7.0, -4.0], lerp(-0.30, -1.15 - k * 0.06, o), (q[0] / 60) * o, 0);
            box(pen, a, 0, 0, q[1] / 2, q[4] + 0.7, q[4], q[1], HAND);
            box(pen, a, 0, q[4] / 2, q[1] - 0.2, q[4] + 0.2, 0.5, 1.6, HAND_D);
            var b = child(a, [0, 0, q[1]], lerp(0.78, 0.30, o), 0, 0);
            box(pen, b, 0, -0.1, q[2] / 2, q[4] + 0.4, q[4] - 0.3, q[2], HAND);
            var c = child(b, [0, -0.1, q[2]], lerp(0.80, 0.26, o), 0, 0);
            box(pen, c, 0, -0.1, q[3] / 2, q[4], q[4] - 0.6, q[3], HAND);
            if (k === 1) {                         // a thimble
              pen.part(c, 'cyl', [0, -0.1, q[3] * 0.62], [q[4] + 1.0, q[3] * 0.9, q[4] + 1.0], STEEL, { rx: H, m: 'metal' });
              pen.part(c, 'cyl', [0, -0.1, q[3] * 0.24], [q[4] + 1.5, 0.6, q[4] + 1.5], BRASS, { rx: H, m: 'metal' });
            } else box(pen, c, 0, q[4] / 2 - 0.34, q[3] - 1.1, q[4] * 0.66, 0.16, 1.7, '#fff3dc');
            if (k === 2) {                         // a thread tied round one, so as not to forget
              box(pen, a, 0, 0, q[1] * 0.45, q[4] + 1.0, q[4] + 0.4, 0.8, RED);
              box(pen, a, 0.9, q[4] / 2 + 0.6, q[1] * 0.45, 1.6, 0.5, 0.5, RED, { rz: 0.6 });
              box(pen, a, -0.9, q[4] / 2 + 0.6, q[1] * 0.45, 1.6, 0.5, 0.5, RED, { rz: -0.6 });
            }
          }
          // the thumb, under it
          var th = child(f, [9.6 * (side > 0 ? 1 : -1), -4.4, -5.0], lerp(0.16, 0.9, 1 - shut), (side > 0 ? -1 : 1) * 0.5, 0);
          box(pen, th, 0, 0, 3.8, 5.0, 4.4, 8.0, HAND);
          box(pen, child(th, [0, 0, 7.6], -0.35, 0, 0), 0, 0, 2.4, 4.6, 3.8, 5.0, HAND);
          // the wrist, the cuff with its frill and its stitching, the sleeve
          box(pen, f, 0, -0.6, -15.6, 13.0, 10.4, 7.0, HAND);
          box(pen, f, 0, -0.6, -21.6, 22.0, 18.4, 6.4, LINEN);
          for (k = 0; k < 7; k++) for (e = -1; e <= 1; e += 2) {
            box(pen, f, (k - 3) * 3.1, -0.6 + e * 9.6, -18.4, 2.6, 1.4 + (k % 2) * 0.6, 3.0, k % 2 ? '#ffffff' : LINEN_D);
            box(pen, f, (k - 3) * 2.6, -0.6 + e * 9.3, -22.4, 1.5, 0.3, 0.5, MADDER);
            if (k < 6) box(pen, f, e * 11.6, -0.6 + (k - 2.5) * 3.0, -18.4, 1.4 + (k % 2) * 0.6, 2.5, 3.0, k % 2 ? '#ffffff' : LINEN_D);
          }
          for (j = 0; j < 7; j++) {
            var w = 23 + j * 1.3;
            box(pen, f, 0, -0.9 - j * 0.3, -28.0 - j * 6.0, w, w * 0.84, 6.1, j % 2 ? '#4a62dc' : INDIGO);
            if (j % 2 === 0) box(pen, f, 0, -0.9 - j * 0.3, -28.0 - j * 6.0, w + 0.3, 1.4, 6.3, WELD);
          }
          // ... and the rest is cloud
          for (k = 0; k < 13; k++) {
            var ca = k * 2.4, cs = 17 + (k % 4) * 5, cx = Math.cos(ca) * (11 + (k % 3) * 5), cy = Math.sin(ca) * 10 - 3;
            pen.part(frame([spec.p[0] + cx + Math.sin(t * 0.3 + k) * 1.2, spec.p[1] + cy, spec.p[2] + side * (66 + (k % 5) * 6)], k, 1), 'sph', [0, 0, 0], [cs * 1.3, cs * 0.86, cs], k % 3 ? WOOL : '#ffd9c8');
          }
        }
      };
    });

    /* The weft: the red thread the shuttle trails back to the edge of the cloth. */
    R.register('loom_weft', function (spec) {
      return {
        radius: 80,
        draw: function (pen, t, ctx) {
          var f = one(ctx, t, spec.mid);
          if (!f) return;
          var q = SM.pose(f.m, 0, f.t), b = SM.pose(f.m, 0, f.t - 0.05), v = (q[2] - b[2]) / 0.05;
          this.to = Math.abs(v) < 0.5 ? (this.to || 1) : (v > 0 ? -1 : 1);
          var end = [spec.p[0] + spec.fell, spec.p[1] + 0.16, spec.p[2] + this.to * 26.6], a = [q[0] + 8.6, spec.p[1] + 0.16, q[2]], m = [spec.p[0] + 18.2, spec.p[1] + 0.16, lerp(q[2], end[2], 0.3)];
          pen.rod(a, m, 0.36, RED, null, 'box');
          pen.rod(m, end, 0.36, RED, null, 'box');
        }
      };
    });

    // ------------------------------------------------------------ the morning
    /* The finished cloth: over the front beam, down, and out over the clouds to
       the sun, every band of it turning from wool into light on the way.
       Whoever has run across it is in it, in their team's colour. */
    R.register('loom_dawn', function (spec) {
      var xs = [0, 3.2, 5.0, 6.2, 8.4, 13, 21, 33], x = 33, step = 14;
      while (x < 880) { x += step; step = Math.min(38, step * 1.09); xs.push(x); }
      function height(u, t, i) {
        var base = u < 33 ? [0, -0.9, -3.6, -9.5, -17, -25, -31, -34][xs.indexOf(u) < 0 ? 7 : Math.min(7, xs.indexOf(u))] : -34 - 8 * Math.sin(Math.min(1, u / 300) * PI) + Math.max(0, u - 420) * 0.075;
        var A = clamp((u - 14) / 200, 0, 1) * 8;
        return base + Math.sin(u * 0.021 - t * 0.8) * A + Math.sin(u * 0.043 - t * 1.1 + i * 0.35) * A * 0.35;
      }
      function wide(u) { return spec.w * (1 + Math.max(0, u - 20) * 0.0046); }
      return {
        radius: 1000,
        event: function (kind, msg, ctx) {
          if (kind !== 'cp' || !SM || !woven || msg.i !== 5) return;
          var all = works(ctx, R.clock()), list = ctx && ctx.players ? ctx.players() : [], team = '';
          for (var i = 0; i < list.length; i++) if (String(list[i].id) === String(msg.id)) team = list[i].team;
          if (!all) return;
          woven.push({ x: spec.p[0] - 20, z: spec.p[2] + ((msg.id * 37) % 41) - 20, run: 5 * all.T.hammer, c: team === 'blue' ? '#3a8aff' : '#ff3a3a' });
          if (woven.length > 40) woven.shift();
        },
        draw: function (pen, t, ctx) {
          var all = works(ctx, t), run = all ? 5 * all.T.hammer : 5 * t, n = 11, i, k;
          for (k = 0; k < xs.length - 1; k++) {
            var u0 = xs[k], u1 = xs[k + 1], far = u0 > 60, w0 = wide((u0 + u1) / 2);
            if (pen.away([spec.p[0] + u0, spec.p[1] - 30, spec.p[2]]) > 1100) continue;
            for (i = 0; i < n; i++) {
              var s = i - (n - 1) / 2, y0 = height(u0, t, i), y1 = height(u1, t, i), dx = u1 - u0, dy = y1 - y0, ln = Math.hypot(dx, dy);
              pen.part(frame([spec.p[0] + (u0 + u1) / 2, spec.p[1] + (y0 + y1) / 2 - 0.3, spec.p[2] + s * w0 / n], 0, 1), 'box', [0, 0, 0],
                       [ln + 0.3, 0.3, w0 / n + 0.15], dawn(Math.abs(s) / (n / 2) * 0.94), { rz: Math.atan2(dy, dx), m: far ? 'neon' : undefined, a: far ? 0.9 : 1 });
            }
          }
          // lines of the pattern going out on it
          for (k = 0; k < 15; k++) {
            var d = mod(run * 1.0 + k * 42, 630), q = at(d, t);
            pen.part(frame([spec.p[0] + q[0], spec.p[1] + q[1] + 0.4, spec.p[2]], 0, 1), 'box', [0, 0, 0], [1.2 + d * 0.006, 0.3, wide(q[0]) - 2], k % 3 ? '#fffbe6' : RED, { m: 'neon', a: 0.85 });
          }
          if (!SM) return;
          for (k = 0; k < woven.length; k++) {
            var w = woven[k], out = w.x + run - w.run - spec.p[0];
            if (out < 2 || out > 820) continue;
            var p = at(out, t), sc = 1.6 + out * 0.02;
            var f = child(frame([spec.p[0] + p[0], spec.p[1] + p[1] + 0.9, spec.p[2] + (w.z - spec.p[2]) * wide(p[0]) / spec.w], 0, sc), [0, 0, 0], 0, 0, p[2]);
            figure(pen, f, w.c, true);
          }
        }
      };
      /* ``d`` along it: how far out, how high, the slope. */
      function at(d, t) {
        for (var k = 0, left = d; k < xs.length - 1; k++) {
          var y0 = height(xs[k], t, 5), y1 = height(xs[k + 1], t, 5), ln = Math.hypot(xs[k + 1] - xs[k], y1 - y0);
          if (left <= ln) return [lerp(xs[k], xs[k + 1], left / ln), lerp(y0, y1, left / ln), Math.atan2(y1 - y0, xs[k + 1] - xs[k])];
          left -= ln;
        }
        return [xs[xs.length - 1], height(xs[xs.length - 1], t, 5), 0];
      }
    });

    /* The sun, in patchwork: it comes up as the race goes on, and when somebody
       is home it is up. */
    R.register('loom_sun', function (spec) {
      var RAD = spec.r || 120, best = -1, level = null, burst = -9, N = 8;
      return {
        radius: 1400,
        event: function (kind, msg) {
          if (kind !== 'cp') return;
          if (msg.finish) { if (best < N) burst = R.clock(); best = N; }
          else if (msg.first && msg.i === 1) best = 1;
          else best = Math.max(best, msg.i);
        },
        update: function (dt) {
          var want = best < 0 ? 0.42 : 0.16 + 0.84 * best / N;
          level = level === null ? want : R.approach(level, want, 0.35, dt);
        },
        draw: function (pen, t) {
          var L = level === null ? 0.42 : level, y = spec.p[1] + RAD * 0.25 + L * 250 + Math.sin(t * 0.2) * 2, f = frame([spec.p[0], y, spec.p[2]], -H, 1), k, j, a;
          var glow = 0.5 + 0.5 * Math.sin(t * 0.7), lit = clamp(1 - (t - burst) / 5, 0, 1);
          for (k = 3; k >= 1; k--) pen.part(f, 'cyl', [0, 0, -k * 3], [RAD * (2 + k * 0.55 + glow * 0.06 + lit * k * 0.4), 1, RAD * (2 + k * 0.55 + glow * 0.06 + lit * k * 0.4)], ['#ffe9a8', '#ffc98a', '#ff9f8a'][k - 1], { rx: H, m: 'neon', a: 0.24 - k * 0.05 });
          // rays: strips of ribbon, turning
          for (k = 0; k < 20; k++) {
            var g = child(f, [0, 0, -1], 0, 0, k / 20 * TAU + t * 0.03), long = k % 2 ? 0.62 : 0.95;
            for (j = 0; j < 4; j++) {
              var r0 = RAD * (1.12 + j * 0.15 * long), w = RAD * (0.15 - j * 0.03);
              box(pen, g, 0, r0 + RAD * 0.07 * long, 0, w, RAD * 0.14 * long, 2, [GOLD, SAFFRON, '#ff8a4a', ROSE][(j + k) % 4], { m: 'neon' });
            }
          }
          // the disc: patches, ring inside ring, stitched round the edge
          pen.part(f, 'cyl', [0, 0, 0], [RAD * 2, 2, RAD * 2], '#fff0a8', { rx: H, m: 'neon' });
          for (k = 0; k < 3; k++) {
            var n = 6 + k * 6, rr = RAD * (0.22 + k * 0.28);
            for (j = 0; j < n; j++) {
              a = j / n * TAU + k * 0.3;
              box(pen, child(f, [Math.cos(a) * rr, Math.sin(a) * rr, 1.6], 0, 0, a), 0, 0, 0, RAD * 0.24, RAD * 0.21, 1, [WELD, '#ffe27a', SAFFRON, '#fff6c8', '#ffc24a'][(j * 2 + k) % 5], { m: 'neon' });
            }
          }
          for (k = 0; k < 40; k++) {
            a = k / 40 * TAU;
            box(pen, child(f, [Math.cos(a) * RAD * 0.96, Math.sin(a) * RAD * 0.96, 2.2], 0, 0, a), 0, 0, 0, 2.6, RAD * 0.09, 1, MADDER, { m: 'neon' });
          }
        }
      };
    });

    // ------------------------------------------------------------ the kitten
    /* The Weaver's kitten, on its cushion beside the cloth: all blocks, grey
       tabby, a red bow.  It watches whoever is nearest, and every ball that
       goes across is one it has just hit. */
    R.register('loom_kitten', function (spec) {
      var look = 0, nod = 0, blink = 0, purr = -9;
      var FUR = '#a3a9c6', FUR_D = '#7c83a8', PALE = '#fdfbff', PINK = '#ff9ab0';
      return {
        radius: 70, blocks: true,
        update: function (dt, t, ctx) {
          var near = nearest(ctx, spec.p, 60, 30), want = Math.sin(t * 0.5) * 0.5, up = Math.sin(t * 0.37) * 0.12;
          if (near) {
            want = clamp(Math.atan2(near.pos[0] - spec.p[0], spec.p[2] - 8 - near.pos[2]) * -1, -1.0, 1.0);
            up = clamp((spec.p[1] + 12 - near.pos[1]) / 40, -0.1, 0.45);
            if (near.d < 30 && t - purr > 7) { purr = t; play(ctx, 'ss_loom_purr', spec.p, 0.7); }
          }
          look = R.approach(look, want, 4, dt);
          nod = R.approach(nod, up, 4, dt);
          blink = Math.sin(t * 0.9) > 0.985 || Math.sin(t * 2.3) > 0.997 ? 1 : 0;
        },
        draw: function (pen, t, ctx) {
          // (facing the cloth: its own forward is -z on the map)
          var f = frame(spec.p, spec.yaw || PI, 1), br = Math.sin(t * 1.6) * 0.18, lanes = spec.lanes || [], k, e;
          var coat = { dec: 'loom_tabby', dw: true };
          box(pen, f, 0, 5.4 + br / 2, -5.0, 14.4, 10.6 + br, 17.0, FUR, coat);          // the back of it
          box(pen, f, 0, 5.6, 4.6, 12.6, 11.0, 7.0, FUR, coat);                          // the chest
          box(pen, f, 0, 4.6, 8.0, 8.0, 8.4, 1.4, PALE);
          for (e = -1; e <= 1; e += 2) {
            box(pen, f, e * 7.0, 3.4, -9.0, 4.4, 6.6, 9.0, FUR, coat);                   // haunches
            box(pen, f, e * 7.4, 0.9, -4.0, 3.4, 1.8, 7.6, PALE);
          }
          // the tail, round the side of it and up, its end twitching
          var q = child(f, [-6.0, 2.4, -13.4], 0, 0, 0), ang = 0;
          for (k = 0; k < 8; k++) {
            ang = -0.34 + Math.sin(t * (k > 4 ? 3.1 : 1.2) - k * 0.6) * (0.05 + k * 0.035);
            q = child(q, [0, 0, k ? -3.3 : 0], k > 3 ? 0.26 : 0, ang, 0);
            box(pen, q, 0, 0, -1.6, 2.5 - k * 0.1, 2.5 - k * 0.1, 3.5, k > 6 ? PALE : (k % 2 ? FUR : FUR_D));
          }
          // the head
          var h = child(f, [0, 12.6 + br, 7.4], nod, look, Math.sin(t * 0.7) * 0.05 + look * 0.1);
          box(pen, h, 0, 2.6, 1.0, 11.4, 9.0, 9.0, FUR, coat);
          box(pen, h, 0, 0.4, 5.8, 6.4, 3.8, 1.6, PALE);                                  // muzzle
          box(pen, h, 0, 1.9, 6.7, 1.5, 0.9, 0.5, PINK);
          box(pen, h, 0, 1.0, 6.68, 0.24, 1.2, 0.2, '#6a5a78');
          for (e = -1; e <= 1; e += 2) {
            box(pen, h, e * 0.8, 0.36, 6.68, 1.5, 0.24, 0.2, '#6a5a78', { rz: e * 0.35 });
            var wide = blink ? 0.3 : 2.6;
            box(pen, h, e * 2.9, 3.6, 5.56, 2.7, wide, 0.24, blink ? '#6a5a78' : '#8affb0');
            if (!blink) {
              box(pen, h, e * 2.9 + look * -0.5, 3.6, 5.7, 1.1, 2.3, 0.12, '#1a2028');
              box(pen, h, e * 2.9 + 0.3, 4.3, 5.78, 0.5, 0.6, 0.1, '#ffffff');
            }
            // ears, pricking up at whatever goes by
            var ear = child(h, [e * 3.9, 7.0, 0.6], 0, 0, e * (-0.16 + Math.max(0, Math.sin(t * 1.9 + e)) * 0.06));
            box(pen, ear, 0, 0.8, 0, 3.4, 1.8, 1.6, FUR);
            box(pen, ear, e * 0.3, 2.2, 0, 2.2, 1.6, 1.4, FUR);
            box(pen, ear, e * 0.5, 3.3, 0, 1.1, 1.2, 1.2, FUR_D);
            box(pen, ear, 0.1 * e, 1.2, 0.82, 1.7, 1.9, 0.16, PINK);
            for (k = -1; k <= 1; k++) box(pen, h, e * 5.4, 1.0 + k * 0.9, 5.6, 5.4, 0.16, 0.16, '#ffffff', { rz: e * k * 0.16, ry: e * -0.3 });
          }
          // a red bow, tied for it by somebody
          box(pen, h, 0, -2.4, 4.2, 8.6, 1.5, 4.6, MADDER);
          for (e = -1; e <= 1; e += 2) box(pen, h, e * 2.4, -2.6, 7.0, 3.6, 2.8, 1.0, MADDER, { rz: e * 0.4 });
          box(pen, h, 0, -2.6, 7.3, 1.4, 1.5, 1.2, MADDER_D);
          // the two paws it plays with: each has a lane, and hits its ball as it sets off
          for (k = 0; k < 2; k++) {
            var it = one(ctx, t, lanes[k]), u = 9;
            if (it) { var per = it.m.s.period, x = mod(it.t + (it.m.s.ph || 0), per); u = x > per - 0.55 ? x - per : x; }
            var lift = u < 0 ? smooth((u + 0.55) / 0.5) : 0, hit = u >= -0.06 && u < 0.5 ? 1 - Math.max(0, u) / 0.5 : 0;
            var sx = (it ? -(it.m.s.a[0] - spec.p[0]) : (k ? -5 : 5)), arm = child(f, [clamp(sx, -6, 6) * 0.72, 4.6, 7.0], lift * -1.0 + hit * 0.34 + 0.34, clamp(sx, -7, 7) * 0.06, 0);
            box(pen, arm, 0, 0, 3.0, 3.7, 3.7, 7.4, FUR, coat);
            box(pen, arm, 0, -0.3, 7.6, 4.2, 3.6, 3.4, PALE);
            for (e = -1; e <= 1; e++) box(pen, arm, e * 1.3, -0.6, 9.5, 1.1, 2.0, 0.6, e ? '#f2e6f4' : PALE);
          }
        }
      };
    });

    // -------------------------------------------------------- under the loom
    /* The treadles, overhead in the treadle room, each on a cord to its harp --
       and what presses them: two feet in socks.  One sock has a hole. */
    R.register('loom_treadles', function (spec) {
      var n = spec.n || 10, L = spec.len || 52, harps = null;
      return {
        radius: 80,
        draw: function (pen, t, ctx) {
          var all = works(ctx, t), i, k, e;
          if (!harps && all) for (i = 0; i < all.items.length; i++) if (all.items[i].kind === 'loom_heddles') harps = all.items[i].id;
          var it = harps === null ? null : one(ctx, t, harps), tip = [];
          for (i = 0; i < n; i++) {
            var off = it ? it.def.offset(it.m, i, it.t) : Math.sin(t + i) * 4 - 4, z = (i - (n - 1) / 2) * 5.2, a = Math.atan2(off * 0.62, L);
            tip.push(a);
            var f = child(frame([spec.p[0], spec.p[1], spec.p[2] + z], 0, 1), [0, 0, 0], 0, 0, a);
            box(pen, f, L / 2, 0, 0, L, 1.3, 2.6, i % 2 ? WALNUT_L : BEECH);
            box(pen, f, L - 5, 0.72, 0, 8, 0.2, 2.2, dawn(Math.abs(z) / 27), { st: 1 });
            pen.part(f, 'cyl', [0, 0, 0], [2.2, 3.0, 2.2], BRASS, { rx: H, m: 'metal' });
            if (it) {
              var q = it.m.s.slats[i], from = point(f, [q[0] - spec.p[0], 0.6, 0]);
              pen.rod(from, [q[0], it.m.s.y + off - 1.0, spec.p[2] + z], 0.24, LINEN, null, 'box');
            }
          }
          for (e = -1; e <= 1; e += 2) {
            // the foot stands on whatever is highest under it
            var high = -99;
            for (i = 0; i < n; i++) if (Math.abs((i - (n - 1) / 2) * 5.2 - e * 11) < 6) high = Math.max(high, Math.tan(tip[i]) * 42);
            var g = child(frame([spec.p[0] + 44, spec.p[1] + 0.7 + high, spec.p[2] + e * 11], 0, 1), [0, 0, 0], 0, 0, Math.sin(t * 1.6 + e) * 0.03 + high * 0.012);
            for (k = 0; k < 7; k++) {
              var c = e < 0 ? (k % 2 ? MADDER : LINEN) : (k % 2 ? TEAL : WELD);
              box(pen, g, 6 - k * 2.9, 2.6 - (k > 4 ? (k - 4) * 0.35 : 0), 0, 3.0, 5.4 - Math.max(0, k - 3) * 0.5, 8.6 + (k > 3 ? 0.8 : 0), c, { dec: 'loom_knit', dw: true });
            }
            for (k = 0; k < 4; k++) {
              var w = e < 0 ? MADDER : TEAL;
              box(pen, g, 5.4 + k * 0.5, 6.4 + k * 2.3, 0, 7.6, 2.4, 7.8, k % 2 ? w : (e < 0 ? LINEN : WELD), { dec: 'loom_knit', dw: true });
            }
            if (e > 0) {                           // the hole, and a toe out of it
              var near = nearest(ctx, [spec.p[0] + 30, spec.p[1] - 14, spec.p[2]], 30, 20), wig = Math.sin(t * (near ? 9 : 2)) * (near ? 0.3 : 0.1);
              box(pen, child(g, [-12.6, 2.2, -2.4], 0, 0, wig), -1.2, 0, 0, 2.8, 2.5, 2.7, HAND);
              box(pen, child(g, [-12.6, 2.2, -2.4], 0, 0, wig), -2.2, 0.9, 0, 1.0, 0.7, 1.9, '#fff3dc');
            }
            // the ankle goes off into a cloud
            for (k = 0; k < 6; k++) pen.part(g, 'sph', [8 + (k % 3) * 3.4, 11 + (k % 2) * 3, (k - 2.5) * 2.4], [9, 6.5, 8], k % 2 ? WOOL : '#ffd9c8');
          }
        }
      };
    });

    /* A mouse, out of blocks. */
    function mouse(pen, f, o) {
      var c = o.c || '#b8a494';
      box(pen, f, 0, 0.75, 0, 0.9, 1.1, 1.2, c);
      box(pen, f, 0, 0.7, 0.1, 0.96, 0.7, 1.06, o.vest || TEAL);
      for (var e = -1; e <= 1; e += 2) {
        box(pen, f, e * 0.3, 0.1, 0.1, 0.34, 0.24, 0.6, '#ffc8c0');
        box(pen, child(f, [e * 0.5, 1.0, 0.3], (o.reach || 0) * (e > 0 ? 1 : -1) - 0.9, 0, 0), 0, -0.35, 0, 0.24, 0.8, 0.24, c);
      }
      var h = child(f, [0, 1.3, 0.25], o.nod || 0, o.look || 0, 0);
      box(pen, h, 0, 0.36, 0.1, 0.92, 0.8, 0.9, c);
      box(pen, h, 0, 0.24, 0.66, 0.44, 0.36, 0.4, '#fff0e4');
      box(pen, h, 0, 0.34, 0.9, 0.18, 0.16, 0.1, '#ff7a90');
      for (e = -1; e <= 1; e += 2) {
        box(pen, h, e * 0.5, 0.95, -0.05, 0.66, 0.66, 0.16, c);
        box(pen, h, e * 0.5, 0.95, 0.05, 0.4, 0.4, 0.1, '#ffb0b8');
        box(pen, h, e * 0.26, 0.5, 0.57, 0.14, 0.18, 0.06, '#1a1a1a');
      }
      var q = child(f, [0, 0.35, -0.6], 0, 0, 0);
      for (var k = 0; k < 4; k++) { q = child(q, [0, 0, k ? -0.5 : 0], k ? 0.12 : 0.2, Math.sin((o.t || 0) * 2 - k * 0.8) * 0.3, 0); box(pen, q, 0, 0, -0.25, 0.13, 0.13, 0.54, '#ffb0b8'); }
    }

    /* The night shift: three mice at a loom of their own, a cotton reel for a
       stool.  What they are weaving is tonight's sunset. */
    R.register('loom_mice', function (spec) {
      return {
        radius: 30, blocks: true,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, spec.yaw || 0, 1), k, e, beat = Math.sin(t * 2.2), fast = Math.sin(t * 3);
          for (e = -1; e <= 1; e += 2) {
            box(pen, f, e * 3.0, 2.4, 0.8, 0.5, 4.8, 0.5, WALNUT);
            box(pen, f, e * 3.0, 1.2, -1.2, 0.4, 2.4, 0.4, WALNUT);
            box(pen, f, e * 3.0, 1.7, -0.2, 0.34, 0.4, 2.6, WALNUT_L);
          }
          box(pen, f, 0, 4.8, 0.8, 7.0, 0.5, 0.6, WALNUT_L);
          for (k = 0; k < 2; k++) {
            var y = (k ? beat : -beat) * 0.35;
            box(pen, f, 0, 3.4 + y, 0.6 + k * 0.5, 5.4, 0.18, 0.2, BRASS);
            for (var j = 0; j < 12; j++) box(pen, f, (j - 5.5) * 0.42, 2.5 + y, 0.6 + k * 0.5, 0.05, 1.7, 0.05, LINEN);
          }
          var SUNSET = ['#2a1a5a', '#5a2a8a', '#a8327a', '#e8524a', '#ff8a3a', '#ffc84a'];
          for (k = 0; k < 6; k++) box(pen, f, 0, 1.96, 1.9 - k * 0.56, 5.2, 0.1, 0.56, SUNSET[k]);
          for (k = 0; k < 6; k++) box(pen, f, 0, 1.6 - k * 0.3, -1.5, 5.2, 0.3, 0.12, SUNSET[5 - k]);
          box(pen, f, fast * 2.4, 2.16, 0.3, 0.9, 0.24, 0.34, RED);
          mouse(pen, child(f, [0, 1.1, -2.9], 0, 0, 0, 1.15), { t: t, reach: beat * 0.5, look: Math.sin(t * 0.7) * 0.3, vest: MADDER });
          box(pen, f, 0, 0.5, -3.0, 1.5, 1.0, 1.5, BEECH_L);
          mouse(pen, child(f, [-4.6, 0, 0.4], 0, H, 0, 1.1), { t: t + 2, c: '#8a7a84', vest: WELD, reach: Math.max(0, fast) * 0.8, look: 0.2 });
          // the third is meant to be working
          var near = nearest(ctx, spec.p, 12, 8), up = near ? 1 : 0;
          mouse(pen, child(f, [4.8, 0, -2.4], up ? 0 : -1.2, -0.8, 0, 1.05), { t: t, c: '#d8c8b0', vest: LEAF, nod: up ? 0 : 0.5, look: up ? Math.sin(t * 2) * 0.4 : 0 });
          box(pen, f, 5.6, 0.3, 1.4, 1.2, 0.6, 1.0, SAFFRON);                            // their cheese
          box(pen, f, 5.3, 0.62, 1.2, 0.3, 0.06, 0.3, '#e08a14');
          // a candle in a thimble
          box(pen, f, -5.0, 0.4, -2.6, 0.8, 0.8, 0.8, STEEL, { m: 'metal' });
          box(pen, f, -5.0, 1.2, -2.6, 0.36, 0.9, 0.36, '#fffaf0');
          box(pen, f, -5.0, 1.9 + Math.sin(t * 13) * 0.04, -2.6, 0.24, 0.5, 0.24, '#ffb43a', { m: 'neon' });
          box(pen, f, -5.0, 1.9, -2.6, 1.6, 1.6, 1.6, '#ffcc6a', { a: 0.12, m: 'neon' });
        }
      };
    });

    /* Somebody who ought to be upstairs. */
    R.register('loom_hammock', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t) {
          var sw = Math.sin(t * 0.9) * 0.12, a = [spec.p[0] - 6.4, spec.p[1] + 6.6, spec.p[2]], b = [spec.p[0] + 6.4, spec.p[1] + 6.6, spec.p[2]], k;
          for (k = 0; k < 2; k++) {
            var q = k ? b : a;
            box(pen, frame([q[0], spec.p[1] + 3.6, q[2]], 0, 1), 0, 0, 0, 0.9, 7.2, 0.9, WALNUT);
          }
          var f = child(frame([spec.p[0], spec.p[1] + 6.6, spec.p[2]], 0, 1), [0, 0, 0], sw, 0, 0), prev = null;
          for (k = 0; k <= 10; k++) {
            var u = k / 10 * 2 - 1, y = -4.2 * (1 - u * u), p = [u * 6.0, y, 0];
            if (prev) pen.part(child(f, [(p[0] + prev[0]) / 2, (p[1] + prev[1]) / 2, 0], 0, 0, Math.atan2(p[1] - prev[1], p[0] - prev[0])), 'box', [0, 0, 0],
                               [Math.hypot(p[0] - prev[0], p[1] - prev[1]) + 0.1, 0.16, k > 1 && k < 10 ? 3.4 : 1.4], k % 2 ? ROSE : LINEN);
            prev = p;
          }
          var F = global.SkySprintFolk;
          if (F) person(pen, child(f, [2.3, -3.7 + Math.sin(t * 1.3) * 0.05, 0], 0, 0, H - 0.06, 0.86), { t: t, la: 0.1, ra: -0.5, hat: F.HATS.nightcap, band: MADDER });
          for (k = 0; k < 3; k++) {
            var v = mod(t * 0.3 + k / 3, 1);
            box(pen, frame([spec.p[0] - 2 - v, spec.p[1] + 4.6 + v * 3.4, spec.p[2]], 0.4, 1), 0, 0, 0, 0.5 + v * 0.6, 0.12, 0.1, '#ffffff', { a: 1 - v, rz: -0.6 });
          }
        }
      };
    });

    // --------------------------------------------- needles, the sewing machine
    R.register('loom_glint', function (spec) {
      return {
        radius: 90,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, H, 1), u = mod(t * 0.35, 1), k, a, near = nearest(ctx, spec.p, 16, 16);
          // the way through, drawn in light
          for (k = 0; k < 18; k++) {
            a = k / 18 * TAU + t * 0.8;
            box(pen, f, Math.cos(a) * (spec.w / 2 - 0.9), Math.sin(a) * (spec.h / 2 - 0.9), 0, 0.5, 0.5, 0.5, k % 2 ? GOLD : '#ff9ab4', { m: 'neon', a: 0.9 });
          }
          pen.part(f, 'cyl', [0, 0, 0], [spec.w - 2, 0.1, spec.h - 2], near ? '#ffffff' : '#ffe9a8', { rx: H, m: 'neon', a: near ? 0.34 : 0.10 + 0.05 * Math.sin(t * 2) });
          // the light going down the steel
          for (k = -1; k <= 1; k += 2) box(pen, f, k * (spec.w / 2 + 1.3), spec.h / 2 - u * spec.h * 2.4, 1.2, 0.5, 6, 0.1, '#ffffff', { m: 'neon', a: 0.7 * Math.sin(u * PI) });
        }
      };
    });

    /* What turns on the sewing machine: the wheel at the back, the spool on
       top, the lever that takes up the thread, and the thread's way down. */
    R.register('loom_sewing', function (spec) {
      return {
        radius: 90,
        draw: function (pen, t, ctx) {
          var all = works(ctx, t), T0 = all ? all.T.hammer : t, a = T0 * 5.4, f = frame(spec.p, 0, 1), k, e;
          var w = child(f, [0, 26, spec.back - 1.6], 0, 0, a);
          pen.part(w, 'torus', [0, 0, 0], [20, 7, 20], '#3a3444', { rx: H });
          pen.part(w, 'torus', [0, 0, -0.3], [18.6, 2.4, 18.6], BRASS, { rx: H, m: 'metal' });
          for (k = 0; k < 5; k++) box(pen, child(w, [0, 0, 0], 0, 0, k / 5 * TAU), 0, 4.4, 0, 1.4, 8.4, 1.2, BRASS, { m: 'metal' });
          pen.part(w, 'cyl', [0, 7.6, -1.8], [1.6, 2.6, 1.6], MADDER, { rx: H });
          pen.part(w, 'cyl', [0, 0, 0], [3.4, 2.2, 3.4], BRASS, { rx: H, m: 'metal' });
          // the spool on its pin
          var s = child(f, [0, spec.top, -18], 0, -T0 * 3, 0);
          pen.part(s, 'cyl', [0, 0.5, 0], [6.2, 1.0, 6.2], BEECH_L);
          pen.part(s, 'cyl', [0, 4.6, 0], [4.6, 7.4, 4.6], RED);
          for (k = 0; k < 5; k++) pen.part(s, 'cyl', [0, 1.8 + k * 1.45, 0], [4.9, 0.7, 4.9], k % 2 ? MADDER : '#ff6a5a');
          pen.part(s, 'cyl', [0, 8.7, 0], [6.2, 1.0, 6.2], BEECH_L);
          box(pen, s, 2.2, 9.25, 0, 1.4, 0.1, 0.6, WALNUT_D);
          pen.part(f, 'cyl', [0, spec.top + 9.8, -18], [0.8, 2.4, 0.8], STEEL, { m: 'metal' });
          // tension disc, take-up lever
          var bob = Math.sin(a * 1.01) * 3.0, hx = 9.0;
          pen.part(f, 'cyl', [hx, 25, 0], [5.0, 1.4, 5.0], STEEL, { rz: H, m: 'metal' });
          pen.part(f, 'cyl', [hx + 0.8, 25, 0], [2.4, 1.2, 2.4], BRASS, { rz: H, m: 'metal' });
          box(pen, f, hx + 0.5, 31 + bob, 2.4, 1.2, 1.2, 4.0, STEEL, { m: 'metal' });
          var run = [[0, spec.top + 7, -15.6], [hx - 2, spec.top + 1.4, -4], [hx + 1.2, 26.6, 1.6], [hx + 1.2, 31 + bob, 4.2], [hx + 0.6, 20, 1.0], [2.0, 15.4, 0]];
          for (k = 1; k < run.length; k++) pen.rod(point(f, run[k - 1]), point(f, run[k]), 0.34, RED, null, 'box');
          // its lamp, under the head
          for (e = -1; e <= 1; e += 2) pen.part(f, 'sph', [e * 6.4, 15.2, 0], [2.0, 1.2, 2.0], '#fff2c0', { m: 'neon' });
        }
      };
    });

    // ------------------------------------------------------ the pattern room
    /* The light that comes down through the holes in the cards: it goes along
       with them, and falls on the loom below. */
    R.register('loom_beams', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t, ctx) {
          var it = one(ctx, t, spec.mid);
          if (!it) return;
          var m = it.m, s = m.s, gold = twistOn(ctx), y = (s.y + spec.foot) / 2, h = s.y - spec.foot - 1;
          for (var k = 0; k < m.bodies; k++) {
            var f = SM.frame(m, k, it.t), j = it.def.number(m, k, it.t), holes = s.punched[mod(j, s.punched.length)], z = f.p[2];
            var a = Math.max(-s.hole[1] / 2, m.z0 - z), b = Math.min(s.hole[1] / 2, m.z1 - z);
            if (b - a < 0.4) continue;
            for (var i = 0; i < holes.length; i++) {
              var x = m.x0 + (holes[i] + 0.5) * m.col, q = frame([x, y, z + (a + b) / 2], 0, 1);
              box(pen, q, 0, 0, 0, s.hole[0], h, b - a, gold ? '#ffd75a' : '#fff0c0', { m: 'neon', a: gold ? 0.11 : 0.06 });
              box(pen, q, 0, -h / 2 + 0.3, 0, s.hole[0] * 1.1, 0.1, (b - a) * 1.1, '#fff6d8', { m: 'neon', a: 0.34 });
            }
          }
        }
      };
    });

    /* The hooks: a row either side, feeling for holes. */
    R.register('loom_hooks', function (spec) {
      var n = spec.n || 18;
      return {
        radius: 50,
        draw: function (pen, t, ctx) {
          var fast = twistOn(ctx) ? 1.6 : 1, f = frame(spec.p, 0, 1);
          for (var k = 0; k < n; k++) {
            var z = (k - (n - 1) / 2) * spec.len / n, beat = Math.floor(t * 1.1 * fast), u = mod(t * 1.1 * fast, 1);
            var a = hash(k * 3.7 + beat * 1.3 + (spec.seed || 0)) > 0.5 ? 1 : 0, b = hash(k * 3.7 + (beat + 1) * 1.3 + (spec.seed || 0)) > 0.5 ? 1 : 0, y = lerp(a, b, smooth(u * 3)) * 3.2 - 1.6;
            box(pen, f, 0, y, z, 0.34, 7.6, 0.34, k % 2 ? BRASS : '#ffe08a', { m: 'metal' });
            box(pen, f, spec.side * 0.5, y + 3.7, z, 1.3, 0.4, 0.4, BRASS, { m: 'metal' });
            box(pen, f, spec.side * 1.0, y + 3.2, z, 0.4, 0.8, 0.4, BRASS, { m: 'metal' });
            pen.part(f, 'sph', [0, y - 4.0, z], [0.9, 0.9, 0.9], y > 0 ? '#8affc0' : MADDER, { m: 'neon' });
          }
        }
      };
    });

    R.register('loom_punch', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t, ctx) {
          var fast = twistOn(ctx) ? 1.7 : 1, b = Math.max(0, Math.sin(t * 4 * fast)), f = frame(spec.p, 0, 1);
          for (var e = -1; e <= 1; e += 2) box(pen, f, e * 1.6, 1.6, 0.4, 0.4, 3.2, 0.6, IRON, { m: 'metal' });
          box(pen, f, 0, 3.2, 0.4, 3.8, 0.6, 0.9, IRON, { m: 'metal' });
          pen.part(f, 'cyl', [0, 2.2 - b * 1.3, 0.4], [0.8, 2.0, 0.8], STEEL, { m: 'metal' });
          pen.part(f, 'sph', [0, 3.7 - b * 1.3, 0.4], [1.1, 0.9, 1.1], MADDER);
          for (var k = 0; k < 3; k++) {
            var u = mod(t * 4 * fast / TAU * 1 + k * 0.1, 1);
            if (u < 0.6) pen.part(f, 'cyl', [(k - 1) * 0.9 * u, 0.5 + u * 3 - u * u * 7, -1.2 * u - 0.4], [0.5, 0.06, 0.5], '#ffe9c0', { rx: t * 9 + k });
          }
        }
      };
    });

    /* She was weaving here before there was a loom, and wants it known. */
    R.register('loom_spider', function (spec) {
      return {
        radius: 40, blocks: true,
        draw: function (pen, t, ctx) {
          var k, e, c = spec.p, near = nearest(ctx, c, 24, 20);
          // her web, across the corner
          for (k = 0; k < 7; k++) {
            var a = -0.2 + k * 0.32, far = [c[0] - 2.6, c[1] + Math.sin(a * 1.6 - 0.9) * 9.5, c[2] + Math.cos(a * 1.6 - 0.9) * 4.6 + 1.0];
            pen.rod([c[0] - 2.2, c[1], c[2]], far, 0.07, '#ffffff', { a: 0.85 }, 'box');
          }
          for (k = 1; k < 5; k++) for (e = 0; e < 6; e++) {
            var p0 = -0.2 + e * 0.32, p1 = p0 + 0.32, rr = k / 4.6;
            pen.rod([c[0] - 2.4, c[1] + Math.sin(p0 * 1.6 - 0.9) * 9.5 * rr, c[2] + (Math.cos(p0 * 1.6 - 0.9) * 4.6 + 1.0) * rr],
                    [c[0] - 2.4, c[1] + Math.sin(p1 * 1.6 - 0.9) * 9.5 * rr, c[2] + (Math.cos(p1 * 1.6 - 0.9) * 4.6 + 1.0) * rr], 0.06, '#ffffff', { a: 0.7 }, 'box');
          }
          var bob = Math.sin(t * 1.1) * 0.3, f = frame([c[0], c[1] - 4 + bob, c[2]], H + Math.sin(t * 0.6) * 0.25, 1.15);
          pen.rod([c[0], c[1] - 2.6 + bob, c[2]], [c[0], c[1] + 11, c[2]], 0.08, '#ffffff', null, 'box');
          box(pen, f, 0, 0, -1.0, 2.2, 2.0, 2.4, '#5a4a7a');
          box(pen, f, 0, 0.2, -1.0, 2.26, 0.5, 1.4, ROSE);
          box(pen, f, 0, 0.1, 0.7, 1.5, 1.4, 1.3, '#6a5a8a');
          for (e = -1; e <= 1; e += 2) {
            box(pen, f, e * 0.34, 0.3, 1.38, 0.46, 0.5, 0.1, '#ffffff');
            box(pen, f, e * 0.34, 0.26, 1.44, 0.2, 0.24, 0.06, '#1a1a1a');
            box(pen, f, e * 0.36, 0.34, 1.42, 0.62, 0.1, 0.06, BRASS);                 // spectacles
            for (k = 0; k < 4; k++) {
              var sw = Math.sin(t * 2.2 + k + e) * 0.12, l = child(f, [e * 0.9, 0.2, 0.5 - k * 0.5], 0, (1.5 - k) * 0.3 * e, e * (0.5 + sw));
              box(pen, l, e * 0.9, 0, 0, 1.9, 0.24, 0.24, '#4a3a6a');
              box(pen, child(l, [e * 1.8, 0, 0], 0, 0, e * -1.3), e * 0.8, 0, 0, 1.7, 0.2, 0.2, '#4a3a6a');
            }
          }
          // the picket sign
          var s = child(f, [2.6, 0.6, 1.6], 0, 0, Math.sin(t * (near ? 7 : 1.5)) * (near ? 0.25 : 0.06));
          box(pen, s, 0, -0.4, 0, 0.2, 4.2, 0.2, BEECH);
          box(pen, s, 0, 2.2, 0.1, 3.8, 2.0, 0.16, '#fffaf0', { dec: 't~UNFAIR!~#fffaf0~#e0322c~1.9' });
          // and knitting, all the same
          box(pen, f, -1.4, -1.4, 1.5, 0.12, 2.0, 0.12, BRASS, { rz: 0.5 + Math.sin(t * 6) * 0.15 });
          box(pen, f, -1.0, -1.4, 1.5, 0.12, 2.0, 0.12, BRASS, { rz: -0.5 - Math.sin(t * 6) * 0.15 });
          box(pen, f, -1.2, -2.6, 1.5, 1.2, 1.5, 0.16, LEAF, { dec: 'loom_knit' });
        }
      };
    });

    // ------------------------------------------- the tapestry, the balcony
    /* Somebody in a bosun's chair, still sewing the last picture on. */
    R.register('loom_bosun', function (spec) {
      return {
        radius: 40,
        draw: function (pen, t) {
          var sw = Math.sin(t * 0.8) * 0.05, f = child(frame([spec.p[0], spec.top + 1, spec.p[2]], -H, 1), [0, 0, 0], 0, 0, sw), L = spec.top + 1 - spec.p[1];
          for (var e = -1; e <= 1; e += 2) box(pen, f, e * 1.3, -L / 2, 0, 0.14, L, 0.14, LINEN);
          box(pen, f, 0, -L, 0, 3.0, 0.3, 1.5, BEECH);
          var pull = mod(t * 0.45, 1), out = pull < 0.5 ? smooth(pull * 2) : 1 - smooth(pull * 2 - 1), g = child(f, [0, -L + 0.1, -0.1], 0, 0, 0);
          person(pen, child(g, [0, -1.2, 0], 0, 0, 0, 0.94), { t: t, sit: 'chair', seat: 1.2, aimR: [-0.6 - out * 1.2, 1.6 + out * 1.0, 1.9 - out * 0.8], aimL: [0.5, 1.5, 1.8], nod: 0.1, hat: 'cap', kit: ['apron'] });
          var h = point(g, [-0.6 - out * 1.6, 3.0 + out * 1.4, 2.1 - out * 0.9]), w = point(g, [0.1, 3.2, 2.9]);
          pen.rod(h, w, 0.12, RED, null, 'box');
          pen.rod(h, [h[0] - 0.9, h[1] + 0.2, h[2]], 0.16, STEEL, { m: 'metal' }, 'box');
        }
      };
    });

    R.register('loom_vane', function (spec) {
      return {
        radius: 60,
        draw: function (pen, t, ctx) {
          var f = frame(spec.p, H + Math.sin(t * 0.4) * 0.5 + Math.sin(t * 1.7) * 0.1, 1);
          pen.part(f, 'cyl', [0, 0, 0], [0.8, 9, 0.8], STEEL, { rx: H, m: 'metal' });
          pen.part(f, 'cone', [0, 0, 5.3], [0.8, 1.8, 0.8], '#ffffff', { rx: H, m: 'metal' });
          pen.part(f, 'torus', [0, 0, -4.9], [2.2, 1.2, 1.4], STEEL, { rz: H, m: 'metal' });
          pen.part(f, 'sph', [0, -0.9, 0], [1.3, 1.3, 1.3], BRASS, { m: 'metal' });
          var prev = point(f, [0, 0, -4.9]);
          for (var k = 1; k < 9; k++) {
            var q = point(f, [Math.sin(t * 3 - k * 0.8) * 0.3 * k, -k * 0.12 + Math.cos(t * 2.2 - k) * 0.2 * k, -4.9 - k * 1.5]);
            pen.rod(prev, q, 0.26, RED, null, 'box');
            prev = q;
          }
        }
      };
    });

    R.register('loom_spyglass', function (spec) {
      return {
        radius: 30,
        draw: function (pen, t, ctx) {
          var near = nearest(ctx, spec.p, 7, 6), f = child(frame(spec.p, near ? H : H + Math.sin(t * 0.3) * 0.7, 1), [0, 0, 0], near ? -0.12 : -0.05, 0, 0);
          pen.part(f, 'cyl', [0, 0, 0.2], [1.1, 2.6, 1.1], BRASS, { rx: H, m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 2.4], [1.5, 2.4, 1.5], MADDER, { rx: H });
          pen.part(f, 'cyl', [0, 0, 3.7], [1.8, 0.4, 1.8], BRASS, { rx: H, m: 'metal' });
          pen.part(f, 'cyl', [0, 0, 3.92], [1.4, 0.06, 1.4], near ? '#ffe9a8' : '#bfe8ff', { rx: H, m: 'neon' });
        }
      };
    });

    /* The lever: up, a steady beat; down, double time.  The dial says so too. */
    R.register('loom_lever', function (spec) {
      var k = 0;
      return {
        radius: 50,
        update: function (dt, t, ctx) { k = R.approach(k, twistOn(ctx) ? 1 : 0, 6, dt); },
        draw: function (pen, t) {
          var f = frame(spec.p, 0, 1), a = lerp(-0.55, 0.75, k) + k * Math.sin(t * 30) * 0.02, g = child(f, [0, 0, 0], 0, 0, -a);
          pen.part(f, 'cyl', [0, 0.6, 0], [3.4, 2.4, 3.4], IRON, { rx: H, m: 'metal' });
          box(pen, g, 0, 3.6, 0, 0.8, 7.2, 0.8, STEEL, { m: 'metal' });
          pen.part(g, 'sph', [0, 7.6, 0], [2.0, 2.0, 2.0], RED);
          var d = child(f, [0, 5.0, -4.0], 0, 0, 0), w = lerp(0.9, -0.9, k) + Math.sin(t * (2 + k * 20)) * 0.05;
          pen.part(d, 'cyl', [0, 0, 0], [6.4, 0.6, 6.4], BRASS, { rx: H, m: 'metal' });
          pen.part(d, 'cyl', [0, 0, 0.2], [5.6, 0.5, 5.6], '#fffaf0', { rx: H });
          for (var j = 0; j < 7; j++) {
            var q = child(d, [0, 0, 0.5], 0, 0, 1.1 - j * 0.367);
            box(pen, q, 0, 2.3, 0, 0.24, 0.7, 0.06, j > 4 ? RED : INK);
          }
          box(pen, child(d, [0, 0, 0.56], 0, 0, w), 0, 1.1, 0, 0.3, 2.5, 0.08, MADDER);
          if (k > 0.5) box(pen, d, 0, -4.0, 0.2, 5.4, 1.1, 0.2, GOLD, { m: 'neon', a: 0.6 + 0.4 * Math.sin(t * 12) });
        }
      };
    });

    /* The bow on the last stitch. */
    R.register('loom_bow', function (spec) {
      var tied = -9;
      return {
        radius: 50,
        event: function (kind, msg) { if (kind === 'cp' && msg.finish) tied = R.clock(); },
        draw: function (pen, t) {
          var f = frame(spec.p, H, 1.15 + Math.max(0, 1 - (t - tied)) * 0.3), e, k, sw = Math.sin(t * 1.4) * 0.05;
          for (e = -1; e <= 1; e += 2) {
            var g = child(f, [0, 0, 0], 0, 0, e * (0.22 + sw));
            box(pen, g, e * 2.3, 1.0, 0, 4.2, 0.9, 1.5, RED);
            box(pen, g, e * 2.3, -1.0, 0, 4.2, 0.9, 1.5, RED);
            box(pen, g, e * 4.3, 0, 0, 0.9, 2.9, 1.5, MADDER);
            var q = child(f, [e * 0.7, -0.6, 0.2], 0, 0, e * 0.5);
            for (k = 0; k < 6; k++) {
              box(pen, q, 0, -0.8, 0, 0.9, 1.7, 0.4, k % 2 ? RED : MADDER);
              q = child(q, [0, -1.5, 0], Math.sin(t * 1.9 - k * 0.7) * 0.2, 0, Math.sin(t * 1.3 - k * 0.6 + e) * 0.16 - e * 0.07);
            }
          }
          box(pen, f, 0, 0, 0.1, 1.7, 1.9, 1.9, MADDER_D);
        }
      };
    });

    // ------------------------------------------------------------- the sky
    /* Wool being drawn up out of the clouds and twisted into yarn, a long way off. */
    R.register('loom_spout', function (spec) {
      var h = spec.h || 180, seed = spec.seed || 0;
      return {
        radius: 300,
        draw: function (pen, t) {
          var n = 30, prev = null;
          for (var k = 0; k < n; k++) {
            var u = k / (n - 1), w = 46 * Math.pow(1 - u, 2.6) + 2.4, a = u * 9 - t * 0.9 + seed, sway = Math.sin(u * 3 + t * 0.2 + seed) * 16 * u;
            var p = [spec.p[0] + sway + Math.cos(a) * w * 0.3, spec.p[1] + u * h, spec.p[2] + Math.cos(u * 2 + seed) * 10 * u + Math.sin(a) * w * 0.3];
            if (u < 0.62) pen.part(frame(p, a, 1), 'sph', [0, 0, 0], [w * 1.5, h / n * 2.3, w * 1.3], k % 2 ? WOOL : '#ffdccb');
            else if (prev) pen.rod(prev, p, w * 0.9, k % 2 ? dawn(u) : WOOL);
            prev = p;
          }
        }
      };
    });

    /* A pair of shears under way, snipping along like a ship with one sail, a
       ribbon astern. */
    R.register('loom_shears', function (spec) {
      return {
        radius: (spec.r || 200) + 80,
        draw: function (pen, t) {
          var RR = spec.r || 200, a = t * 0.045, p = [spec.p[0] + Math.cos(a) * RR, spec.p[1] + Math.sin(t * 0.3) * 5, spec.p[2] + Math.sin(a) * RR];
          var f = child(frame(p, -a, 1), [0, 0, 0], Math.sin(t * 0.3 + 1) * -0.06, 0, Math.sin(t * 0.5) * 0.1), cut = 0.20 + 0.18 * Math.sin(t * 1.6), e, k;
          for (e = -1; e <= 1; e += 2) {
            var b = child(f, [0, e * 0.5, 0], 0, e * cut, 0);
            box(pen, b, e * 0.6, 0, 11, 3.6, 0.9, 20, STEEL, { m: 'metal' });
            box(pen, b, e * 1.4, 0, 22, 2.0, 0.9, 5, '#eef4ff', { m: 'metal' });
            box(pen, b, e * -1.0, 0, 11, 0.5, 1.0, 20, '#ffffff', { m: 'metal' });
            box(pen, b, e * -1.2, 0, -5, 2.4, 1.2, 10, GOLD, { m: 'metal' });
            pen.part(b, 'torus', [e * -3.4, 0, -14], [11, 6, 14], GOLD, { m: 'metal' });
          }
          pen.part(f, 'cyl', [0, 0, 0], [2.6, 3.0, 2.6], BRASS_D, { m: 'metal' });
          var prev = point(f, [0, 0, -21]);
          for (k = 1; k < 18; k++) {
            var ak = a - k * 0.03, q = [spec.p[0] + Math.cos(ak) * (RR + Math.sin(t * 2 - k * 0.6) * k * 0.25) , p[1] + Math.sin(t * 1.6 - k * 0.55) * k * 0.3, spec.p[2] + Math.sin(ak) * (RR + Math.sin(t * 2 - k * 0.6) * k * 0.25)];
            var m = [(prev[0] + q[0]) / 2, (prev[1] + q[1]) / 2, (prev[2] + q[2]) / 2], ln = Math.hypot(q[0] - prev[0], q[1] - prev[1], q[2] - prev[2]);
            pen.part(frame(m, Math.atan2(q[0] - prev[0], q[2] - prev[2]), 1), 'box', [0, 0, 0], [0.3, 3.4, ln + 0.4], k % 2 ? ROSE : '#ffb0c4', { rx: -Math.atan2(q[1] - prev[1], Math.hypot(q[0] - prev[0], q[2] - prev[2])) });
            prev = q;
          }
        }
      };
    });

    /* Moths as big as gliders: fond of wool, drawn to lamps. */
    R.register('loom_moths', function (spec) {
      var n = spec.n || 4, seed = spec.seed || 0, TONE = ['#e8c8a0', '#d8a888', '#f2dcc0', '#c89a80', '#eabfae'];
      return {
        radius: (spec.r || 100) + 60, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var k = i + seed, a = t * (0.06 + hash(k) * 0.05) * (i % 2 ? 1 : -1) + hash(k * 3.1) * TAU, rr = spec.r * (0.45 + 0.55 * hash(k * 5.7));
            var at = function (q) { return [spec.p[0] + Math.cos(q) * rr, spec.p[1] + Math.sin(q * 3 + k) * 9 + hash(k * 7) * 30 + Math.sin(t * 2.3 + k) * 1.6, spec.p[2] + Math.sin(q) * rr * 0.8]; };
            var p = at(a), q = at(a + (i % 2 ? 0.02 : -0.02)), f = child(frame(p, Math.atan2(q[0] - p[0], q[2] - p[2]), 1.3), [0, 0, 0], -0.1, 0, Math.sin(t * 0.7 + k) * 0.2);
            var beat = Math.sin(t * 7 + k * 2), c = TONE[k % 5];
            box(pen, f, 0, 0, 0, 1.3, 1.3, 2.4, '#8a6a58');
            box(pen, f, 0, -0.1, -2.1, 1.0, 1.0, 2.6, '#b08a70');
            box(pen, f, 0, 0.3, 1.5, 1.2, 1.1, 1.0, '#fff0dc');
            for (var e = -1; e <= 1; e += 2) {
              box(pen, f, e * 0.4, 0.5, 2.04, 0.44, 0.44, 0.14, '#2a2028');
              box(pen, f, e * 0.6, 1.3, 2.3, 0.14, 0.14, 1.8, '#8a6a58', { ry: e * 0.5, rx: -0.5 });
              var w = child(f, [e * 0.5, 0.3, 0.3], 0, 0, e * (0.15 + beat * 0.75));
              box(pen, w, e * 2.9, 0, 0.5, 5.4, 0.16, 3.4, c, { dec: 'loom_moth', dw: true });
              box(pen, w, e * 2.1, -0.06, -2.1, 3.8, 0.16, 2.6, SM ? SM.mix(c, '#8a5a50', 0.2) : c, { dec: 'loom_moth', dw: true });
            }
          }
        }
      };
    });

    /* Birds that were only a pattern until a moment ago: they come up off the
       cloth in a line, flat as stitches, and then they fly. */
    R.register('loom_birds', function (spec) {
      var n = spec.n || 14;
      return {
        radius: 500, blocks: true,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var u = mod(t * 0.045 + i * 0.022 + Math.floor(i / 5) * 0.2, 1), g = i % 5, side = (g % 2 ? 1 : -1) * Math.ceil(g / 2), free = smooth((u - 0.06) / 0.16);
            var d = u * 560 - Math.abs(side) * 7, x = spec.p[0] + 4 + d, y = spec.p[1] - 40 + 2 + Math.pow(u, 0.8) * 190 * free + Math.sin(t * 1.3 + i) * 2 * free, z = spec.p[2] + side * (4 + 5 * free) + (Math.floor(i / 5) - 1) * 26 + Math.sin(u * 7 + Math.floor(i / 5)) * 40 * free;
            var f = child(frame([x, y, z], H - Math.cos(u * 7 + Math.floor(i / 5)) * 0.35 * free, 1.5), [0, 0, 0], -0.25 * free, 0, 0), flap = Math.sin(t * 8 + i * 1.3) * 0.7 * free, c = ['#ffffff', '#fff0c8', '#ffd0dc'][Math.floor(i / 5) % 3];
            box(pen, f, 0, 0, 0, 0.7, 0.16 + 0.5 * free, 2.4, c);
            box(pen, f, 0, 0.1 * free, 1.4, 0.55, 0.16 + 0.4 * free, 0.8, c);
            box(pen, f, 0, 0, 1.95, 0.2, 0.16, 0.5, SAFFRON);
            box(pen, f, 0, 0, -1.6, 1.0, 0.12, 1.1, i % 2 ? MADDER : INDIGO);
            for (var e = -1; e <= 1; e += 2) {
              var w = child(f, [e * 0.3, 0.1, 0.2], 0, e * 0.5, e * flap);
              box(pen, w, e * 1.3, 0, 0, 2.4, 0.12, 1.1, c);
              box(pen, child(w, [e * 2.5, 0, 0], 0, e * 0.3, e * flap * 0.6), e * 0.9, 0, 0, 1.9, 0.1, 0.8, i % 2 ? MADDER : INDIGO);
            }
          }
        }
      };
    });

    /* Loose ends, drifting. */
    R.register('loom_strands', function (spec) {
      var n = spec.n || 20;
      return {
        radius: (spec.r || 200) + 100,
        draw: function (pen, t) {
          for (var i = 0; i < n; i++) {
            var a = t * (0.02 + hash(i) * 0.02) + i * 2.4, rr = spec.r * (0.35 + 0.65 * hash(i * 3.3)), c = [spec.p[0] + Math.cos(a) * rr, spec.p[1] + (hash(i * 5.1) - 0.5) * 90 + Math.sin(t * 0.3 + i) * 4, spec.p[2] + Math.sin(a) * rr], prev = null;
            for (var k = 0; k < 7; k++) {
              var q = [c[0] + (k - 3) * 2.6, c[1] + Math.sin(k * 0.9 + t * 1.1 + i) * 1.8, c[2] + Math.cos(k * 0.7 + t * 0.8 + i * 2) * 2.2];
              if (prev) pen.rod(prev, q, 0.24, DAWN[i % 10], null, 'box');
              prev = q;
            }
          }
        }
      };
    });
  }

  // =============================================================== sounds
  if (GA && GA.register) {
    // a wooden works: clacks, thumps, creaks
    GA.register('ss_loom_clack', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1500, dur: 0.035, gain: 0.22 * vol });
      this.tone({ type: 'triangle', freq: 310, freqEnd: 190, dur: 0.06, gain: 0.10 * vol });
    });
    GA.register('ss_loom_creak', function (vol) {
      this.tone({ type: 'sawtooth', freq: 150, freqEnd: 205, dur: 0.22, gain: 0.03 * vol });
      this.noise({ filter: 'bandpass', freq: 700, freqEnd: 980, dur: 0.18, gain: 0.05 * vol });
    });
    GA.register('ss_loom_beat', function (vol) {
      this.noise({ filter: 'lowpass', freq: 420, freqEnd: 120, dur: 0.24, gain: 0.5 * vol });
      this.tone({ type: 'sine', freq: 92, freqEnd: 44, dur: 0.3, gain: 0.34 * vol });
      this.later(30, function () { this.noise({ filter: 'highpass', freq: 3600, dur: 0.05, gain: 0.12 * vol }); });
    });
    GA.register('ss_loom_launch', function (vol) {
      this.noise({ filter: 'bandpass', freq: 500, freqEnd: 2400, dur: 0.4, gain: 0.24 * vol });
      this.tone({ type: 'triangle', freq: 220, freqEnd: 660, dur: 0.3, gain: 0.12 * vol });
    });
    // the shuttle going, and being caught
    GA.register('ss_loom_shuttle', function (vol) {
      this.noise({ filter: 'bandpass', freq: 380, freqEnd: 1500, dur: 0.75, gain: 0.34 * vol });
      this.tone({ type: 'sine', freq: 130, freqEnd: 260, dur: 0.6, gain: 0.10 * vol });
    });
    GA.register('ss_loom_catch', function (vol) {
      this.noise({ filter: 'lowpass', freq: 300, dur: 0.16, gain: 0.44 * vol });
      this.tone({ type: 'sine', freq: 150, freqEnd: 78, dur: 0.2, gain: 0.24 * vol });
      this.later(60, function () { this.noise({ filter: 'bandpass', freq: 1300, dur: 0.03, gain: 0.16 * vol }); });
    });
    GA.register('ss_loom_shot', function (vol) {
      this.noise({ filter: 'highpass', freq: 2400, freqEnd: 900, dur: 0.35, gain: 0.16 * vol });
      this.tone({ type: 'triangle', freq: 1320, freqEnd: 440, dur: 0.28, gain: 0.08 * vol });
    });
    // soft things
    GA.register('ss_loom_bat', function (vol) {
      this.noise({ filter: 'lowpass', freq: 620, dur: 0.1, gain: 0.3 * vol });
      this.tone({ type: 'sine', freq: 240, freqEnd: 130, dur: 0.14, gain: 0.14 * vol });
    });
    GA.register('ss_loom_flump', function (vol) {
      this.noise({ filter: 'lowpass', freq: 380, freqEnd: 160, dur: 0.2, gain: 0.36 * vol });
      this.tone({ type: 'sine', freq: 170, freqEnd: 90, dur: 0.16, gain: 0.16 * vol });
    });
    GA.register('ss_loom_slap', function (vol) {
      this.noise({ filter: 'bandpass', freq: 1100, freqEnd: 420, dur: 0.14, gain: 0.42 * vol });
      this.later(70, function () { this.noise({ filter: 'lowpass', freq: 700, dur: 0.2, gain: 0.16 * vol }); });
    });
    GA.register('ss_loom_splosh', function (vol) {
      this.noise({ filter: 'lowpass', freq: 900, freqEnd: 260, dur: 0.5, gain: 0.4 * vol });
      [0, 90, 170].forEach(function (ms, i) {
        this.later(ms, function () { this.tone({ type: 'sine', freq: 300 + i * 130, freqEnd: 620 + i * 190, dur: 0.12, gain: 0.10 * vol }); });
      }, this);
    });
    GA.register('ss_loom_whistle', function (vol) {
      this.noise({ filter: 'bandpass', freq: 900, freqEnd: 2600, dur: 1.2, gain: 0.16 * vol });
      this.tone({ type: 'sine', freq: 880, freqEnd: 1480, dur: 1.1, gain: 0.05 * vol });
      this.tone({ type: 'sine', freq: 1108, freqEnd: 1864, dur: 1.1, gain: 0.035 * vol });
    });
    GA.register('ss_loom_purr', function (vol) {
      for (var i = 0; i < 16; i++) this.later(i * 46, function () { this.noise({ filter: 'lowpass', freq: 150, dur: 0.034, gain: 0.34 * vol }); });
    });
    // needles, buttons, cards
    GA.register('ss_loom_stitch', function (vol) {
      this.tone({ type: 'square', freq: 1250, freqEnd: 820, dur: 0.03, gain: 0.05 * vol });
      this.noise({ filter: 'bandpass', freq: 2600, dur: 0.03, gain: 0.2 * vol });
      this.later(50, function () { this.noise({ filter: 'lowpass', freq: 320, dur: 0.07, gain: 0.3 * vol }); });
    });
    GA.register('ss_loom_prick', function (vol) {
      this.tone({ type: 'triangle', freq: 1900, freqEnd: 2600, dur: 0.07, gain: 0.14 * vol });
      this.later(70, function () { this.tone({ type: 'sine', freq: 640, freqEnd: 300, dur: 0.24, gain: 0.14 * vol }); });
    });
    GA.register('ss_loom_button', function (vol) {
      this.tone({ type: 'sine', freq: 620, dur: 0.06, gain: 0.14 * vol });
      this.later(70, function () { this.tone({ type: 'sine', freq: 930, dur: 0.09, gain: 0.12 * vol }); });
    });
    GA.register('ss_loom_zip', function (vol) { this.noise({ filter: 'bandpass', freq: 700, freqEnd: 3000, dur: 0.4, gain: 0.2 * vol }); });
    GA.register('ss_loom_drop', function (vol) {
      this.tone({ type: 'triangle', freq: 720, freqEnd: 90, dur: 0.7, gain: 0.18 * vol });
      this.noise({ filter: 'bandpass', freq: 1700, freqEnd: 300, dur: 0.5, gain: 0.16 * vol });
    });
    // the warp, a string at a time: a low pentatonic at the edges, high in the middle
    [880.0, 783.99, 659.26, 587.33, 523.25, 440.0, 392.0, 329.63].forEach(function (freq, i) {
      GA.register('ss_loom_pluck' + i, function (vol) {
        this.tone({ type: 'triangle', freq: freq, dur: 0.9, gain: 0.10 * vol });
        this.tone({ type: 'sine', freq: freq * 2.003, dur: 0.5, gain: 0.05 * vol });
        this.noise({ filter: 'bandpass', freq: freq * 3, dur: 0.02, gain: 0.08 * vol });
      });
    });
    // the lever thrown: a ratchet, a bell, and the whole loom getting into its stride
    GA.register('ss_twist_double_time', function (vol) {
      var i;
      for (i = 0; i < 5; i++) this.later(i * 45, function () { this.noise({ filter: 'bandpass', freq: 2100, dur: 0.03, gain: 0.24 * vol }); });
      this.later(260, function () {
        [1046.5, 1318.5, 1568.0].forEach(function (f) { this.tone({ type: 'sine', freq: f, dur: 1.1, gain: 0.07 * vol }); }, this);
      });
      for (i = 0; i < 10; i++) {
        this.later(420 + i * 105 - i * i * 2, function () {
          this.noise({ filter: 'bandpass', freq: 1500, dur: 0.03, gain: 0.2 * vol });
          this.tone({ type: 'triangle', freq: 300, freqEnd: 180, dur: 0.05, gain: 0.1 * vol });
        });
      }
    });
  }

  // ==== arrival and picture ====
  var Intro = global.AreaIntro;
  if (Intro) {
    Intro.register('ss_loom', {
      name: 'The Great Loom',
      tagline: 'They are weaving the morning. Run across it before it is finished -- and follow the red thread.',
      accent: '#ff5f4a',
      cues: [[0.4, 'ss_loom_pluck3', 1.0], [1.0, 'ss_loom_pluck1', 1.0], [1.6, 'ss_loom_pluck0', 1.0]],
      draw: function (ctx, t) {
        var K = Intro.kit, VW = K.VW, VH = K.VH;
        ctx.fillStyle = '#1a1030'; ctx.fillRect(0, 0, VW, VH);
        for (var i = 0; i < 10; i++) { ctx.fillStyle = DAWN[9 - i]; ctx.fillRect(0, 300 + i * 32, VW * K.seg(t, 0.3 + i * 0.12, 1.4 + i * 0.12), 26); }
        ctx.fillStyle = RED; ctx.fillRect(0, 296 + Math.sin(t * 30) * 4 * Math.exp(-t), VW, 6);
      },
      title: function (ctx, t, d, run) {
        var K = Intro.kit, SSI = global.SkySprintScenes || {};
        ctx.save(); ctx.globalAlpha = run.alpha * K.seg(t, 1.2, 1.8);
        if (SSI.titleText) SSI.titleText(ctx, (run.info.name || 'The Great Loom').toUpperCase(), 800, 180, 1100, 100, '#fff6dc', '#a81f22', 10);
        ctx.restore();
      }
    });
  }
  var Thumbs = global.Thumbs;
  if (Thumbs && Thumbs.registerWorld) {
    Thumbs.registerWorld('ss_loom', {
      sky: { top: '#3d62d8', horizon: '#ffc59c', sun: [0.8, 0.5, 0.3], clouds: 0.4, tint: '#ffe8cc' },
      camera: [[34, 22, 40], [0, 8, -4], 54],
      build: function (parts, k) {
        for (var i = 0; i < 19; i++) k.box([(i - 9) * 1.6, 0, 0], [1.5, 0.8, 34], dawn(Math.abs(i - 9) / 9.5));
        for (var s = -1; s <= 1; s += 2) k.box([s * 17, 10, -4], [3, 34, 3], WALNUT);
        k.box([0, 26, -4], [38, 3, 3], WALNUT_L);
        k.box([0, 1.6, 6], [13, 2, 4], BEECH_L, { st: 1 });
        k.player(0, 6, 0.3, { y: 2.6, anim: 'run', time: 0.3 });
      }
    });
  }
})(window);
