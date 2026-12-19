/* The people on the maps: mannequins.

   Every person a map stands about in it -- the drinkers on a pub's
   verandah, a crowd cheering a regatta, a stoker at the coal stage, the
   swagman by his billabong -- is one figure: the avatar's own build
   (static/js/engine/avatar.js, the male one: the rounded head on its short
   neck, the two-piece trunk, the hips, the softened limbs and the feet),
   faceless, and always in the mannequin's own colours: tailor's beige for
   the head and the arms, a brown top, charcoal trousers and shoes.  It is
   the shop dummy a summoned helper is drawn as (static/js/game/gear.js),
   and it stands exactly as tall as a player.

   What somebody is doing is said with a hat, a little kit and the way they
   stand and move -- never with a face, a skin or an outfit.  A stockman
   has his akubra, a tourist a sun hat, sunnies and a camera held up at the
   view, and a drinker's schooner comes up to where a mouth would be.

     Mannequin.draw(pen, f, o) -> {pelvis, trunk, head, top, arm: {l, r},
                                   hand: {l, r}, foot: {l, r}}

   ``f`` is a rigs frame (static/js/game/rigs.js) with the feet at its
   origin and the figure facing its +z.  Everything in ``o`` is optional:

     the pose  la, ra       the arms' swing (radians): 0 hangs down, -PI/2
                            points straight ahead, -PI straight up
               lx, rx       the arms out to the side (positive opens them)
               aimL, aimR   [x, y, z] in the trunk (x to the figure's left,
                            y up from the waist, z ahead): point the arm at
                            it instead -- the hand lands as near as it reaches
               ll, rl       the legs' swing, as the arms'
               lk, rk       the knees (a bent knee shows the leg in two)
               spread       both legs out to the side (a wide stance)
               lean, twist, sway   the trunk, about the waist
               nod, turn, tilt     the head, about the top of the neck
               bob          lift (or drop) the whole body
               sit          'chair': on a seat ``seat`` high, thighs level and
                            shins down; 'ground': legs out in front
               sitK         1 sat (the default), 0 stood up, between: getting
                            up or sitting down
                            'astride': in a saddle whose top is the frame's
                            origin, legs round the barrel, feet in the stirrups
     the kit   hat          a name (Mannequin.HATS) or fn(pen, top, o), ``top``
                            being a frame on the crown of the head
               hatColour, band   its colours (each hat has its own)
               kit          small things worn: 'sunnies', 'neckerchief',
                            'scarf', 'apron', 'backpack', 'swag', 'satchel',
                            'vest', 'lanyard', 'tie', 'armband' -- a name,
                            {k: name, c: colour}, or fn(pen, body, frames, o)
               hold, holdL  a prop in the right (left) hand: a name
                            (Mannequin.PROPS) or fn(pen, hand, o, side), with
                            holdColour / holdColourL; ``hand`` is a level frame
                            at the hand facing the way the trunk does, tilted
                            toward the body by tip / tipL
               play         an instrument played (Mannequin.PLAY: 'guitar'),
                            the hands put on it
     and       scale        the figure's size (a child is about 0.78)
               t            the clock, for what a hat or a prop does by
                            itself (corks swinging, a flag flying)

   The right hand is the figure's right: -x, as on the avatar.

   How people move, each a pose for draw (Mannequin.merge combines them,
   later ones winning):

     walk(phase, amp)   a stride: the legs, the arms against them, and the
                        dip at the bottom of it that keeps both feet down
     run(phase, amp)    the same, longer, with the lean and the bounce
     idle(t, seed)      standing about: breathing, the weight shifting, a
                        look round now and then
     cheer(t, seed)     both arms up and pumping, a jump now and then
     clap(t, seed)      hands together in front of the chest
     wave(t, side)      one arm up and going
     sip(t, seed, side) a drink coming up to the face, a swallow, down again
     talk(t, seed, side)   a hand going as they talk
     aim(side, target)  the swing and roll that point an arm at a point */
(function (global) {
  'use strict';

  var TAU = Math.PI * 2;
  var SKIN = '#e8d9b8';     // tailor's beige: the head, the neck, the arms
  var TOP = '#6a5a48';      // the brown top
  var LEGS = '#3a3d42';     // the charcoal trousers, the hips and the shoes

  /* The build: the avatar's male one, read from the engine when it is
     loaded so a mannequin can never drift from a player's size, with the
     same numbers here for anywhere it is not. */
  var FALLBACK = {
    head: { size: [1.46, 1.28, 1.40], centre: [0, 4.76, 0], mesh: 'rhead',
            neck: { size: [0.70, 0.30, 0.66], y: 4.03 } },
    torso: [{ size: [2.00, 1.39, 1.06], y: 3.315 }, { size: [1.94, 0.94, 1.02], y: 2.47 }],
    hips: { size: [1.96, 0.38, 1.06], y: 2.06 },
    arm: { size: [0.82, 2.02, 0.96], x: 1.36, pivotY: 3.98 },
    leg: { size: [1.00, 2.00, 1.02], x: 0.52, pivotY: 2.00 },
    foot: { size: [1.06, 0.28, 1.24], z: 0.10 }
  };
  var BODY = null;
  function body() {
    if (BODY) return BODY;
    var A = global.Avatar;
    var b = (A && A.RIG && A.RIG.bodies && A.RIG.bodies.male) || FALLBACK;
    var waist = b.leg.pivotY;
    var neckTop = b.head.neck.y + b.head.neck.size[1] / 2;
    BODY = {
      waist: waist,
      torso: b.torso.map(function (s) { return { size: s.size.slice(), y: s.y - waist }; }),
      hips: { size: b.hips.size.slice(), y: b.hips.y - waist },
      neck: { size: b.head.neck.size.slice(), y: b.head.neck.y - waist },
      // the head nods about the top of the neck, not about its own middle
      headPivot: neckTop - waist,
      head: { size: b.head.size.slice(), y: b.head.centre[1] - neckTop, mesh: b.head.mesh || 'rhead' },
      crown: b.head.centre[1] + b.head.size[1] / 2 - neckTop,
      arm: { size: b.arm.size.slice(), x: b.arm.x, y: b.arm.pivotY - waist },
      leg: { size: b.leg.size.slice(), x: b.leg.x },
      foot: { size: b.foot.size.slice(), z: b.foot.z }
    };
    return BODY;
  }

  // ------------------------------------------------------------- frames
  function R() { return global.Rigs; }
  function child(f, o, rx, ry, rz, s) { return R().child(f, o, rx, ry, rz, s); }
  function point(f, o) { return R().point(f, o); }
  /* A frame at ``p`` turned the way ``like`` is. */
  function levelAt(p, like) { return { p: p, r: like.r, s: like.s }; }

  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function num(v, d) { return v === undefined || v === null ? d : v; }
  function hash(n) { var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function smooth(k) { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); }

  /* The swing and roll that point an arm from its shoulder at ``target``
     (in the trunk: x to the figure's left, y up from the waist, z ahead).
     The arm's own turn is a roll then a swing (the renderer's yaw, pitch,
     roll order, as on the avatar), so the arm's direction is
     (sin r, -cos r cos s, -cos r sin s) and both come straight back out. */
  function aim(side, target) {
    var B = body();
    var dx = target[0] - side * B.arm.x, dy = target[1] - B.arm.y, dz = target[2];
    var l = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
    dx /= l; dy /= l; dz /= l;
    var r = Math.asin(clamp(dx, -1, 1));
    var c = Math.cos(r) || 1e-6;
    return { swing: Math.atan2(-dz / c, -dy / c), roll: r };
  }

  /* Sculpted meshes (static/js/engine/shapes.js) placed the way the
     catalogue's items are authored (app/models/modeling.py place): the mesh
     scaled by ``k`` on its native size, with the point ``anchor`` of its own
     modelling space landing on ``at``.  Where the meshes are missing the
     plain primitive of about the same bulk stands in. */
  var STAND_IN = { hemi: 'sph', capcrown: 'sph', brim: 'cyl', ring: 'cyl', flare: 'cyl', cask: 'cyl',
                   cowbrim: 'cyl', visor: 'box', peak: 'box', bell: 'cyl', tricorn: 'cyl', disc: 'cyl' };
  function place(pen, f, t, at, k, c, anchor, o) {
    if (typeof k === 'number') k = [k, k, k];
    var S = global.Shapes;
    var nat = S && S.native && S.native[t], cen = S && S.centre && S.centre[t];
    if (!nat) {
      pen.part(f, STAND_IN[t] || 'box', at, [k[0], k[1] * 0.3, k[2]], c, o);
      return;
    }
    var size = [nat[0] * k[0], nat[1] * k[1], nat[2] * k[2]];
    var a = anchor || cen;
    var off = [(cen[0] - a[0]) * k[0], (cen[1] - a[1]) * k[1], (cen[2] - a[2]) * k[2]];
    if (o && (o.rx || o.ry || o.rz)) {
      var turned = R().rot(o.rx || 0, o.ry || 0, o.rz || 0);
      off = [turned[0] * off[0] + turned[1] * off[1] + turned[2] * off[2],
             turned[3] * off[0] + turned[4] * off[1] + turned[5] * off[2],
             turned[6] * off[0] + turned[7] * off[1] + turned[8] * off[2]];
    }
    pen.part(f, t, [at[0] + off[0], at[1] + off[1], at[2] + off[2]], size, c, o);
  }

  /* A colour a little darker (k < 0) or lighter (k > 0). */
  var shades = {};
  function shade(hex, k) {
    var key = hex + k;
    if (shades[key]) return shades[key];
    var n = parseInt(String(hex).slice(1), 16);
    var ch = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map(function (v) {
      v = k < 0 ? v * (1 + k) : v + (255 - v) * k;
      return Math.max(0, Math.min(255, Math.round(v)));
    });
    var out = '#' + ch.map(function (v) { return (v < 16 ? '0' : '') + v.toString(16); }).join('');
    shades[key] = out;
    return out;
  }

  // =============================================================== hats
  /* Every hat is drawn on ``top``: a frame on the crown of the head (the
     avatar's hat anchor, RIG.headTop), y up, z the way the face looks.  The
     head is 1.46 across and 1.40 deep, a rounded box whose corners reach
     further than its sides, so anything that goes round it is either wide
     enough to clear the corners (about 1.85 for a round crown) or a rounded
     box itself.  The shapes are the catalogue's own hats
     (app/models/cosmetics.py) with the trimmings left off, since a hat at
     a regatta is seen from across a creek, not in an item thumbnail. */
  var HATS = {
    // the Australian bushman's: a broad, nearly flat brim, a pinched crown
    akubra: function (pen, f, o) {
      var c = o.hatColour || '#7a5a3a', near = pen.near !== false;
      place(pen, f, 'brim', [0, -0.08, 0], [2.9, 1.1, 2.78], shade(c, -0.08), [0, 0, 0]);
      place(pen, f, 'cask', [0, -0.06, 0], [1.56, 0.74, 1.48], c, [0, 0, 0]);
      place(pen, f, 'hemi', [0, 0.64, 0], [1.3, 0.3, 1.22], c, [0, 0, 0]);
      pen.part(f, 'cyl', [0, 0.08, 0], [1.6, 0.18, 1.52], o.band || '#2e2016');
      // the dent along the crown
      if (near) pen.part(f, 'rbox', [0, 0.78, -0.06], [0.12, 0.06, 0.8], shade(c, -0.28), { rx: 0.1 });
    },
    // the swagman's: an akubra with corks on strings round the brim
    cork: function (pen, f, o) {
      HATS.akubra(pen, f, o);
      if (pen.near === false) return;
      // nine, one at the middle of the front: two side by side across the
      // front would hang just where a pair of eyes would be
      var t = o.t || 0;
      for (var k = 0; k < 9; k++) {
        var a = k / 9 * TAU, sw = Math.sin(t * 3.1 + k * 1.7) * 0.28;
        var hang = child(f, [Math.sin(a) * 1.3, -0.06, Math.cos(a) * 1.26], sw, a, 0);
        pen.part(hang, 'box', [0, -0.26, 0], [0.03, 0.52, 0.03], '#d8cfb8');
        pen.part(hang, 'cyl', [0, -0.6, 0], [0.16, 0.26, 0.16], '#c8a070');
      }
    },
    // the cattleman's, with the brim curled up at the sides
    cowboy: function (pen, f, o) {
      var c = o.hatColour || '#8a5a2b';
      place(pen, f, 'cowbrim', [0, -0.04, 0], [2.52, 2.1, 2.52], shade(c, -0.06), [0, 0, 0]);
      place(pen, f, 'cask', [0, 0, 0], [1.52, 0.86, 1.44], c, [0, 0, 0]);
      place(pen, f, 'hemi', [0, 0.82, 0], [1.3, 0.42, 1.22], c, [0, 0, 0]);
      pen.part(f, 'cyl', [0, 0.14, 0], [1.56, 0.18, 1.48], o.band || '#3b2312');
      // the cattleman's crease down the crown
      if (pen.near !== false) pen.part(f, 'rbox', [0, 0.98, -0.08], [0.14, 0.07, 0.9], shade(c, -0.3), { rx: 0.12 });
    },
    // a baseball cap, its bill to the front (o.backwards turns it round)
    cap: function (pen, f, o) {
      var c = o.hatColour || '#c4281c', Rc = 0.924;
      var g = o.backwards ? child(f, [0, 0, 0], 0, Math.PI, 0) : f;
      place(pen, g, 'capcrown', [0, -0.27, 0], [2 * Rc, 1.55, 2 * Rc * 0.97], c, [0, 0, 0]);
      place(pen, g, 'visor', [0, -0.17, 0], [2 * Rc, 2 * Rc * 1.15, 2 * Rc], o.band || shade(c, -0.18), [0, 0, 0]);
      pen.part(g, 'sph', [0, 0.535, 0], [0.2, 0.12, 0.2], shade(c, -0.25));
    },
    // a sun visor: just the band and the bill
    visor: function (pen, f, o) {
      var c = o.hatColour || '#f2f2ee';
      pen.part(f, 'rbox', [0, -0.3, 0], [1.56, 0.26, 1.5], c);
      place(pen, f, 'visor', [0, -0.2, 0], [1.85, 2.1, 1.85], o.band || shade(c, -0.12), [0, 0, 0]);
    },
    // a wide, soft straw sun hat with a ribbon round it
    sunhat: function (pen, f, o) {
      var c = o.hatColour || '#e8d49a';
      place(pen, f, 'brim', [0, -0.16, 0], [3.3, 1.2, 3.2], shade(c, -0.05), [0, 0, 0]);
      place(pen, f, 'hemi', [0, -0.3, 0], [1.88, 1.5, 1.82], c, [0, 0, 0]);
      pen.part(f, 'cyl', [0, -0.04, 0], [1.86, 0.2, 1.8], o.band || '#c8484a');
    },
    // the terry-towelling bucket hat of every cricket ground and caravan park
    bucket: function (pen, f, o) {
      var c = o.hatColour || '#f2f0e8';
      place(pen, f, 'bell', [0, -0.3, 0], [2.26, 0.66, 2.26], shade(c, -0.05), [0, 0, 0]);
      pen.part(f, 'cyl', [0, 0.26, 0], [1.8, 0.8, 1.76], c);
      pen.part(f, 'sph', [0, 0.66, 0], [1.8, 0.16, 1.76], c);
      pen.part(f, 'cyl', [0, -0.05, 0], [1.84, 0.13, 1.8], o.band || shade(c, -0.2));
    },
    beanie: function (pen, f, o) {
      var c = o.hatColour || '#2f5fa8';
      place(pen, f, 'hemi', [0, -0.3, 0], [1.85, 2.0, 1.8], c, [0, 0, 0]);
      place(pen, f, 'cask', [0, -0.36, 0], [2.2, 0.38, 2.14], o.band || shade(c, -0.15), [0, 0, 0]);
      pen.part(f, 'sph', [0, 0.76, 0], [0.48, 0.44, 0.48], o.band || shade(c, 0.35));
    },
    // a band round the brow (a crew in a race, a runner)
    headband: function (pen, f, o) {
      var c = o.hatColour || '#c8302a';
      pen.part(f, 'rbox', [0, -0.34, 0], [1.56, 0.26, 1.5], c);
      if (pen.near !== false) {
        pen.part(f, 'box', [0.12, -0.42, -0.8], [0.18, 0.4, 0.06], c, { rx: -0.3, rz: 0.3 });
        pen.part(f, 'box', [-0.1, -0.44, -0.8], [0.16, 0.36, 0.06], shade(c, -0.15), { rx: -0.25, rz: -0.35 });
      }
    },
    tophat: function (pen, f, o) {
      var c = o.hatColour || '#16171b';
      place(pen, f, 'brim', [0, -0.05, 0], [2.12, 1.7, 2.02], c, [0, 0, 0]);
      place(pen, f, 'flare', [0, 0, 0], [1.36, 1.46, 1.3], shade(c, 0.05), [0, 0, 0]);
      pen.part(f, 'cyl', [0, 0.17, 0], [1.25, 0.26, 1.19], o.band || '#7a1414');
    },
    bowler: function (pen, f, o) {
      var c = o.hatColour || '#1e1c1a';
      place(pen, f, 'brim', [0, -0.08, 0], [2.18, 1.3, 2.08], c, [0, 0, 0]);
      place(pen, f, 'hemi', [0, -0.32, 0], [1.86, 2.0, 1.8], shade(c, 0.06), [0, 0, 0]);
      pen.part(f, 'cyl', [0, 0.0, 0], [1.88, 0.16, 1.82], o.band || '#0e0d0c');
    },
    // a flat straw boater with its ribbon
    boater: function (pen, f, o) {
      var c = o.hatColour || '#e8d49a';
      place(pen, f, 'brim', [0, -0.08, 0], [2.6, 1.0, 2.5], c, [0, 0, 0]);
      pen.part(f, 'cyl', [0, 0.18, 0], [1.88, 0.56, 1.82], shade(c, 0.05));
      pen.part(f, 'cyl', [0, 0.08, 0], [1.9, 0.22, 1.84], o.band || '#2a3a6a');
    },
    hardhat: function (pen, f, o) {
      var c = o.hatColour || '#f2b01e';
      place(pen, f, 'hemi', [0, -0.22, 0], [1.7, 1.92, 1.78], c, [0, 0, 0]);
      place(pen, f, 'ring', [0, -0.27, 0], [1.86, 0.5, 1.94], shade(c, -0.08), [0, 0, 0]);
      place(pen, f, 'peak', [0, -0.2, 0], [1.76, 1.76, 1.76], shade(c, -0.08), [0, 0, 0]);
      pen.part(f, 'rbox', [0, 0.7, 0], [0.16, 0.08, 0.7], shade(c, -0.12));
    },
    // a peaked cap: police, a ship's officer, a conductor, a porter
    peaked: function (pen, f, o) {
      var c = o.hatColour || '#1f2f4a';
      pen.part(f, 'cyl', [0, -0.1, 0], [1.86, 0.42, 1.8], o.band || shade(c, -0.25));
      pen.part(f, 'cyl', [0, 0.2, 0.06], [2.0, 0.26, 1.94], c, { rx: -0.08 });
      place(pen, f, 'peak', [0, -0.22, 0], [1.9, 1.6, 1.9], '#141414', [0, 0, 0]);
      if (pen.near !== false) pen.part(f, 'box', [0, 0.02, 0.93], [0.26, 0.22, 0.04], o.badge || '#d8b84a', { m: 'metal' });
    },
    chef: function (pen, f, o) {
      var c = o.hatColour || '#f6f6f2';
      pen.part(f, 'cyl', [0, 0.05, 0], [1.88, 0.7, 1.82], c);
      pen.part(f, 'sph', [0, 0.78, 0], [2.1, 1.3, 2.04], c);
    },
    beret: function (pen, f, o) {
      var c = o.hatColour || '#1a1a2a';
      pen.part(f, 'sph', [-0.12, 0.0, 0], [1.98, 0.5, 1.9], c, { rz: 0.12 });
      pen.part(f, 'rbox', [0, -0.18, 0], [1.54, 0.16, 1.48], shade(c, -0.2));
    },
    // a cloth tied over the head, the ends at the back
    bandana: function (pen, f, o) {
      var c = o.hatColour || '#b83a3a';
      place(pen, f, 'hemi', [0, -0.25, 0], [1.84, 0.82, 1.78], c, [0, 0, 0]);
      pen.part(f, 'rbox', [0, -0.3, 0], [1.56, 0.17, 1.5], shade(c, -0.1));
      pen.part(f, 'sph', [0, -0.28, -0.8], [0.3, 0.22, 0.2], shade(c, -0.1));
    }
  };

  // ================================================================ kit
  /* Small things worn, drawn on the trunk (and the head for sunnies).
     Each stands just proud of what it lies on (the avatar's LIES_ON). */
  var KIT = {
    sunnies: function (pen, B, fr, c) {
      var h = fr.head, y = B.head.y + 0.1, z = B.head.size[2] / 2 + 0.03;
      pen.part(h, 'rbox', [-0.33, y, z], [0.5, 0.3, 0.06], c || '#16181c', { m: 'glass' });
      pen.part(h, 'rbox', [0.33, y, z], [0.5, 0.3, 0.06], c || '#16181c', { m: 'glass' });
      pen.part(h, 'box', [0, y + 0.07, z], [0.24, 0.06, 0.05], '#2a2a2e');
      pen.part(h, 'box', [0.74, y + 0.08, 0.1], [0.05, 0.06, 1.2], '#2a2a2e');
      pen.part(h, 'box', [-0.74, y + 0.08, 0.1], [0.05, 0.06, 1.2], '#2a2a2e');
    },
    // a cloth knotted at the throat, its point down the chest
    neckerchief: function (pen, B, fr, c) {
      var T = fr.trunk, y = B.neck.y;
      pen.part(T, 'cyl', [0, y - 0.06, 0], [0.84, 0.2, 0.8], c || '#c8282a');
      pen.part(T, global.Shapes && global.Shapes.native && global.Shapes.native.tri ? 'tri' : 'wedge',
               [0, y - 0.37, B.torso[0].size[2] / 2 + 0.07], [0.82, 0.66, 0.08], c || '#c8282a',
               { rz: Math.PI });
    },
    scarf: function (pen, B, fr, c) {
      var T = fr.trunk, y = B.neck.y;
      pen.part(T, 'cyl', [0, y - 0.04, 0], [0.98, 0.34, 0.94], c || '#b8343a');
      pen.part(T, 'rbox', [0.42, y - 0.75, 0.56], [0.36, 1.2, 0.1], c || '#b8343a', { rz: 0.06 });
    },
    apron: function (pen, B, fr, c) {
      var T = fr.trunk, P = fr.pelvis, front = B.torso[0].size[2] / 2 + 0.05;
      pen.part(T, 'box', [0, 1.05, front], [1.3, 1.1, 0.06], c || '#f2f0ea');
      pen.part(P, 'box', [0, -0.25, B.hips.size[2] / 2 + 0.06], [1.6, 1.2, 0.06], c || '#f2f0ea');
      pen.part(T, 'box', [0, 0.5, 0], [B.torso[1].size[0] + 0.08, 0.12, B.torso[1].size[2] + 0.08], c || '#f2f0ea');
    },
    backpack: function (pen, B, fr, c) {
      var T = fr.trunk, back = -B.torso[0].size[2] / 2;
      pen.part(T, 'rbox', [0, 1.05, back - 0.36], [1.4, 1.5, 0.7], c || '#3a6a5a');
      pen.part(T, 'rbox', [0, 0.62, back - 0.74], [1.0, 0.6, 0.16], shade(c || '#3a6a5a', -0.15));
      for (var s = -1; s <= 1; s += 2) {
        pen.part(T, 'box', [s * 0.55, 1.4, B.torso[0].size[2] / 2 + 0.03], [0.2, 1.1, 0.05], '#2a2a2a');
        pen.part(T, 'box', [s * 0.55, 1.98, 0], [0.2, 0.05, 1.1], '#2a2a2a');
      }
    },
    // a bedroll strapped across the back of the shoulders
    swag: function (pen, B, fr, c) {
      var T = fr.trunk, back = -B.torso[0].size[2] / 2;
      pen.part(T, 'cyl', [0, 1.55, back - 0.4], [0.8, 2.6, 0.8], c || '#5a6a3a', { rz: Math.PI / 2 });
      pen.part(T, 'box', [0.5, 1.2, 0], [0.14, 1.6, B.torso[0].size[2] + 0.08], '#3a2a1a', { rz: -0.5 });
    },
    satchel: function (pen, B, fr, c) {
      var T = fr.trunk, P = fr.pelvis, w = B.torso[0].size;
      pen.part(T, 'box', [0, 1.1, w[2] / 2 + 0.04], [0.16, 2.3, 0.05], '#3a2a1a', { rz: 0.62 });
      pen.part(T, 'box', [0, 1.1, -w[2] / 2 - 0.04], [0.16, 2.3, 0.05], '#3a2a1a', { rz: -0.62 });
      pen.part(P, 'rbox', [-1.08, 0.1, 0.1], [0.32, 0.8, 0.9], c || '#7a5a3a');
    },
    // a high-visibility vest: the panels and the silver bands
    vest: function (pen, B, fr, c) {
      var T = fr.trunk, s0 = B.torso[0].size, s1 = B.torso[1].size;
      pen.part(T, 'rbox', [0, B.torso[0].y, 0], [s0[0] + 0.1, s0[1] + 0.02, s0[2] + 0.1], c || '#e8f03a');
      pen.part(T, 'rbox', [0, B.torso[1].y + 0.12, 0], [s1[0] + 0.1, s1[1] * 0.7, s1[2] + 0.1], c || '#e8f03a');
      pen.part(T, 'box', [0, 0.72, 0], [s1[0] + 0.14, 0.14, s1[2] + 0.14], '#d8dde2', { m: 'metal' });
      pen.part(T, 'box', [0, 1.25, 0], [s0[0] + 0.14, 0.14, s0[2] + 0.14], '#d8dde2', { m: 'metal' });
    },
    lanyard: function (pen, B, fr, c) {
      var T = fr.trunk, z = B.torso[0].size[2] / 2 + 0.04;
      pen.part(T, 'box', [0.28, 1.6, z], [0.06, 0.8, 0.04], c || '#2f6ad8', { rz: -0.35 });
      pen.part(T, 'box', [-0.28, 1.6, z], [0.06, 0.8, 0.04], c || '#2f6ad8', { rz: 0.35 });
      pen.part(T, 'box', [0, 1.05, z + 0.01], [0.42, 0.56, 0.04], '#f2f2ee');
    },
    tie: function (pen, B, fr, c) {
      var T = fr.trunk, z = B.torso[0].size[2] / 2 + 0.04;
      pen.part(T, 'box', [0, 1.85, z], [0.22, 0.16, 0.05], c || '#7a1a2a');
      pen.part(T, 'box', [0, 1.25, z], [0.24, 1.05, 0.05], c || '#7a1a2a');
    },
    armband: function (pen, B, fr, c) {
      var a = fr.arm.l;
      pen.part(a, 'rlimb', [0, -0.55, 0], [B.arm.size[0] + 0.08, 0.32, B.arm.size[2] + 0.08], c || '#c8302a');
    }
  };

  // ============================================================== props
  /* Things carried, each drawn on a level frame at the hand: y up, z the
     way the trunk faces, the origin where the fingers close.  ``side`` is
     -1 for the right hand, 1 for the left (x points to the figure's left). */
  var PROPS = {
    // a schooner of beer: the glass, the beer, its head
    beer: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.18, 0.32], [0.44, 0.8, 0.44], '#e8f0f2', { m: 'glass', a: 0.5 });
      pen.part(h, 'cyl', [0, 0.1, 0.32], [0.38, 0.6, 0.38], '#d89a2a', { a: 0.92 });
      pen.part(h, 'cyl', [0, 0.47, 0.32], [0.4, 0.12, 0.4], '#fbf6e8');
    },
    stubby: function (pen, h) {
      pen.part(h, 'cyl', [0, 0.1, 0.3], [0.34, 0.62, 0.34], '#5a3214', { m: 'glass' });
      pen.part(h, 'cyl', [0, 0.52, 0.3], [0.16, 0.26, 0.16], '#5a3214', { m: 'glass' });
      pen.part(h, 'cyl', [0, 0.08, 0.3], [0.37, 0.3, 0.37], '#f2f2ee');
    },
    // an enamel camp mug
    mug: function (pen, h, o, side) {
      var c = o.propColour || '#2a5a8a';
      pen.part(h, 'cyl', [0, 0.12, 0.3], [0.44, 0.46, 0.44], c);
      pen.part(h, 'cyl', [0, 0.355, 0.3], [0.46, 0.04, 0.46], '#e8e8e4', { m: 'metal' });
      pen.part(h, 'torus', [-side * 0.24, 0.12, 0.3], [0.26, 0.06, 0.26], c, { rz: Math.PI / 2 });
    },
    billy: function (pen, h) {
      pen.part(h, 'cyl', [0, -0.55, 0.12], [0.62, 0.7, 0.62], '#3a3a3a', { m: 'metal' });
      pen.part(h, 'torus', [0, -0.12, 0.12], [0.6, 0.04, 0.6], '#9a9a9a', { m: 'metal', rx: Math.PI / 2 });
    },
    camera: function (pen, h, o, side) {
      pen.part(h, 'rbox', [-side * 0.28, 0.1, 0.22], [0.78, 0.5, 0.34], '#1a1a1c');
      pen.part(h, 'cyl', [-side * 0.28, 0.08, 0.48], [0.3, 0.3, 0.3], '#2a2a2e', { rx: Math.PI / 2 });
      pen.part(h, 'cyl', [-side * 0.28, 0.08, 0.64], [0.22, 0.04, 0.22], '#6a8aa8', { rx: Math.PI / 2, m: 'glass' });
    },
    binoculars: function (pen, h, o, side) {
      for (var s = -1; s <= 1; s += 2) {
        pen.part(h, 'cyl', [-side * 0.3 + s * 0.2, 0.1, 0.3], [0.26, 0.6, 0.26], '#22252a', { rx: Math.PI / 2 });
      }
      pen.part(h, 'box', [-side * 0.3, 0.1, 0.3], [0.2, 0.12, 0.3], '#2a2d32');
    },
    phone: function (pen, h) {
      pen.part(h, 'rbox', [0, 0.25, 0.12], [0.36, 0.66, 0.06], '#1a1a1e', { rx: -0.2 });
    },
    // a paper shopping bag with the greens sticking out of it
    bag: function (pen, h) {
      pen.part(h, 'box', [0, -0.62, 0.1], [0.82, 1.0, 0.56], '#c8a26a');
      pen.part(h, 'box', [0, -0.13, 0.1], [0.84, 0.04, 0.58], '#b08a52');
      pen.part(h, 'box', [0.16, -0.02, 0.06], [0.12, 0.5, 0.12], '#4a8a3a', { rz: 0.2 });
      pen.part(h, 'sph', [-0.14, -0.1, 0.16], [0.3, 0.26, 0.3], '#e8c870');
    },
    // a hand flag on its stick, flying
    flag: function (pen, h, o) {
      var c = o.propColour || '#c8302a', t = o.t || 0;
      pen.part(h, 'cyl', [0, 0.9, 0.1], [0.08, 2.0, 0.08], '#e8e0d0');
      var fly = child(h, [0, 1.6, 0.1], 0, Math.sin(t * 7 + (o.seed || 0)) * 0.35, 0);
      pen.part(fly, 'box', [0, 0, -0.55], [0.04, 0.6, 1.1], c);
    },
    // an Australian rules football
    footy: function (pen, h) {
      pen.part(h, 'sph', [0, 0.2, 0.36], [0.56, 0.56, 0.86], '#b8282a');
    },
    // a long stick with a marshmallow on the end
    toast: function (pen, h) {
      // held out and down, so the marshmallow is over the embers
      pen.part(h, 'cyl', [0, -0.56, 1.4], [0.07, 3.0, 0.07], '#8a6a42', { rx: Math.PI / 2 + 0.38 });
      pen.part(h, 'cyl', [0, -1.07, 2.7], [0.26, 0.3, 0.26], '#f6eee0', { rx: Math.PI / 2 + 0.38 });
    }
  };

  // ======================================================== instruments
  /* Something played (``play``): the instrument is held against the trunk
     and the hands are put on it -- these arms are one rigid piece each, so
     an instrument is held where a hand at the end of a straight arm can be
     on it: a guitar's neck runs forward and out to the left, the way a
     player sitting by a fire holds it, the strumming hand over the sound
     hole and the other along the neck, moving from chord to chord. */
  var PLAY = {
    guitar: (function () {
      // where it is held, in the trunk: the body on the right thigh, the neck
      // out to the left, turned a little toward whoever is listening -- a
      // placement worked out so that a straight arm from each shoulder lands
      // on it (the strumming hand over the sound hole, the other on the neck)
      var O = [-0.5, 0.8, 1.1], YAW = -0.25, ROLL = 0.05;
      var X = [Math.cos(YAW) * Math.cos(ROLL), Math.sin(ROLL), -Math.sin(YAW) * Math.cos(ROLL)];
      var Z = [Math.sin(YAW), 0, Math.cos(YAW)];
      function on(u, w, dy) {
        return [O[0] + X[0] * u + Z[0] * w, O[1] + X[1] * u + (dy || 0), O[2] + X[2] * u + Z[2] * w];
      }
      return {
        arms: function (t, seed) {
          var strum = Math.sin(t * 11 + seed * 3.1) * 0.15;
          var chord = Math.floor(t * 0.9 + seed) % 3;
          return { aimR: on(0.12, 0.26, strum), aimL: on(1.75 + chord * 0.12, 0.1),
                   nod: 0.24 + Math.sin(t * 2.2 + seed) * 0.04, tilt: Math.sin(t * 1.1 + seed) * 0.08,
                   turn: -0.12 };
        },
        draw: function (pen, T, o) {
          var c = o.playColour || '#b8743a';
          var G = child(T, O, 0, YAW, ROLL);
          // the lower bout and the upper, the top facing out; the sound hole,
          // the bridge; the neck and the head
          pen.part(G, 'cyl', [-0.25, 0, 0], [1.55, 0.42, 1.55], c, { rx: Math.PI / 2 });
          pen.part(G, 'cyl', [0.62, 0, 0], [1.2, 0.4, 1.2], c, { rx: Math.PI / 2 });
          if (pen.near !== false) {
            pen.part(G, 'cyl', [0.22, 0, 0.215], [0.42, 0.02, 0.42], '#2a1a10', { rx: Math.PI / 2 });
            pen.part(G, 'box', [-0.72, 0, 0.215], [0.14, 0.5, 0.04], '#2a1a10');
          }
          pen.part(G, 'box', [2.35, 0, 0.07], [2.3, 0.24, 0.14], '#4a2e1a');
          pen.part(G, 'box', [3.72, 0, 0.05], [0.5, 0.36, 0.13], '#3a2414');
        }
      };
    })()
  };

  // ============================================================= poses
  function merge() {
    var out = {};
    for (var i = 0; i < arguments.length; i++) {
      var p = arguments[i];
      if (!p) continue;
      for (var k in p) if (p.hasOwnProperty(k)) out[k] = p[k];
    }
    return out;
  }

  /* A stride.  The legs are rigid, so with the hips held level the feet
     would leave the ground at the ends of the stride; the body comes down
     by exactly what keeps the leading heel and the trailing toe on it
     (a compass gait), which is also what makes a walk read as weight. */
  function walk(phase, amp) {
    amp = amp === undefined ? 0.55 : amp;
    var s = Math.sin(phase), a = amp * s;
    var B = body();
    return { ll: a, rl: -a, la: -a * 0.85, ra: a * 0.85, lx: 0.05, rx: 0.05,
             bob: -B.waist * (1 - Math.cos(a)), lean: 0.05, sway: s * 0.025, twist: -s * 0.06 };
  }
  function run(phase, amp) {
    amp = amp === undefined ? 0.85 : amp;
    var s = Math.sin(phase), a = amp * s;
    var B = body();
    return { ll: a, rl: -a, la: -0.35 - a * 0.9, ra: -0.35 + a * 0.9, lx: 0.1, rx: 0.1,
             bob: -B.waist * (1 - Math.cos(a)) + Math.abs(Math.cos(phase)) * 0.3, lean: 0.16,
             twist: -s * 0.1 };
  }
  /* Standing about.  A slow breath, the weight settling on one leg and
     then the other every so often, and now and then a look round. */
  function idle(t, seed) {
    seed = seed || 0;
    var breath = Math.sin(t * 1.3 + seed * 2.1);
    var shift = clamp(Math.sin(t * 0.13 + seed * 4.7) * 3, -1, 1);
    var glance = Math.sin(t * 0.21 + seed * 7.3);
    return { la: breath * 0.03, ra: -breath * 0.03, lx: 0.07, rx: 0.07,
             ll: -0.02 * shift, rl: 0.02 * shift, sway: shift * 0.025, bob: breath * 0.015,
             turn: (Math.abs(glance) > 0.75 ? glance : 0) * 0.6, nod: Math.sin(t * 0.37 + seed) * 0.05 };
  }
  function cheer(t, seed) {
    seed = seed || 0;
    var pump = Math.sin(t * 6.5 + seed * 2.3);
    var jump = Math.max(0, Math.sin(t * 3.1 + seed * 1.9));
    return { la: -2.75 + pump * 0.3, ra: -2.75 - pump * 0.3, lx: 0.32, rx: 0.32,
             bob: jump * jump * jump * 0.7, nod: -0.18, lean: -0.04,
             turn: Math.sin(t * 0.8 + seed) * 0.25 };
  }
  function clap(t, seed) {
    // the arms are as thick as a hand is wide: centres 0.84 apart is palms together
    var apart = 0.42 + Math.abs(Math.sin(t * 7 + (seed || 0))) * 0.36;
    return { aimL: [apart, 1.35, 1.5], aimR: [-apart, 1.35, 1.5], nod: -0.05 };
  }
  function wave(t, side) {
    side = side || -1;
    var w = Math.sin(t * 7) * 0.35;
    var out = {};
    if (side < 0) { out.ra = -2.65; out.rx = 0.3 + w; } else { out.la = -2.65; out.lx = 0.3 + w; }
    return out;
  }
  /* A drink coming up.  Every ``every`` seconds or so (each drinker on a
     beat of their own) the glass rises to the face over half a second,
     tips while they swallow, and comes down again; between drinks it is
     held at the waist. */
  function sip(t, seed, side) {
    side = side || -1;
    seed = seed || 0;
    var every = 6.5 + hash(seed * 3.7) * 4;
    var u = (t + hash(seed) * every) % every;
    var up = u < 0.55 ? smooth(u / 0.55) : (u < 1.9 ? 1 : 1 - smooth((u - 1.9) / 0.6));
    var drink = u > 0.55 && u < 1.9 ? Math.sin((u - 0.55) / 1.35 * Math.PI) : 0;
    var rest = [side * 1.42, 0.2, 0.8], mouth = [side * 0.26, 2.62, 0.95];
    var p = [rest[0] + (mouth[0] - rest[0]) * up, rest[1] + (mouth[1] - rest[1]) * up,
             rest[2] + (mouth[2] - rest[2]) * up];
    var out = { nod: -0.3 * drink, tip: 0.15 + 0.5 * up + 0.4 * drink };
    out[side < 0 ? 'aimR' : 'aimL'] = p;
    return out;
  }
  function talk(t, seed, side) {
    side = side || 1;
    seed = seed || 0;
    var beat = Math.sin(t * 3.6 + seed * 2.9), big = Math.max(0, Math.sin(t * 0.7 + seed * 1.3));
    var out = { nod: Math.sin(t * 4.3 + seed) * 0.06 + big * 0.05, tilt: Math.sin(t * 0.9 + seed) * 0.06 };
    var sw = -0.75 - beat * 0.22 - big * 0.4, ox = 0.12 + big * 0.25;
    if (side < 0) { out.ra = sw; out.rx = ox; } else { out.la = sw; out.lx = ox; }
    return out;
  }

  // ============================================================== draw
  function draw(pen, f, o) {
    o = o || {};
    var B = body();
    var g = o.scale && o.scale !== 1 ? child(f, [0, 0, 0], 0, 0, 0, o.scale) : f;
    var near = pen.near !== false;
    var inst = o.play && PLAY[o.play];
    if (inst) o = merge(o, inst.arms(o.t || 0, o.seed || 0));
    var sit = o.sit || null;
    var ll = num(o.ll, 0), rl = num(o.rl, 0), lk = num(o.lk, 0), rk = num(o.rk, 0);
    var waist = B.waist + num(o.bob, 0);
    var seated = false;
    var spreadSit = 0;
    if (sit === 'astride') {
      /* In the saddle: the frame's origin is the top of the seat, the
         thighs go forward and out round the animal's barrel and the shins
         hang down to the stirrups. */
      waist = num(o.seat, 0) + 0.32 + num(o.bob, 0);
      ll = -0.62 + num(o.ll, 0); rl = -0.62 + num(o.rl, 0);
      lk = 0.95 + num(o.lk, 0); rk = 0.95 + num(o.rk, 0);
      spreadSit = 0.6;
      seated = true;
      sit = null;
    }
    if (sit) {
      /* Seated: on a chair the thighs lie level on a seat ``seat`` high and
         the shins hang straight down; on the ground the legs lie out in
         front.  ``sitK`` runs from 1 (sat) to 0 (stood up), and on the way
         the legs swing down only as fast as the body rises, so the feet
         stay on the ground rather than through it. */
      var e = smooth(num(o.sitK, 1));
      var deepLeg = B.leg.size[2] / 2;
      var chair = sit === 'chair';
      var sitWaist = chair ? num(o.seat, 1.2) + deepLeg : deepLeg + num(o.seat, 0);
      waist = waist + (sitWaist - waist) * e;
      var thigh = chair ? Math.PI / 2 : Math.PI / 2 - 0.06;
      var reach = chair ? 0 : Math.acos(clamp(waist / B.leg.size[1], 0, 1));
      var swingTo = -Math.max(thigh * e, reach);
      // anything asked of the legs (an idle's weight shift) rides on top
      ll = swingTo + num(o.ll, 0); rl = swingTo + num(o.rl, 0);
      if (chair) { lk = Math.PI / 2 * e + num(o.lk, 0); rk = Math.PI / 2 * e + num(o.rk, 0); }
      seated = e > 0.5;
    }
    var P = child(g, [0, waist, 0], 0, num(o.hipTurn, 0), 0);
    var T = child(P, [0, 0, 0], num(o.lean, 0), num(o.twist, 0), num(o.sway, 0));
    var H = child(T, [0, B.headPivot, 0], num(o.nod, 0), num(o.turn, 0), num(o.tilt, 0));
    var top = child(H, [0, B.crown, 0], 0, 0, 0);

    // ---- the legs, from the hips; a bent knee shows the shin on its own
    var legs = [[1, ll, lk], [-1, rl, rk]];
    var feet = {};
    var spread = num(o.spread, sit === 'ground' ? 0.05 : spreadSit);
    for (var i = 0; i < 2; i++) {
      var side = legs[i][0], swing = legs[i][1], knee = legs[i][2];
      var L = child(P, [side * B.leg.x, 0, 0], swing, 0, side * spread);
      var len = B.leg.size[1];
      var footAt;
      if (Math.abs(knee) > 0.02) {
        var half = len / 2;
        pen.part(L, 'rlimb', [0, -half / 2 - 0.03, 0], [B.leg.size[0], half + 0.12, B.leg.size[2]], LEGS);
        var K = child(L, [0, -half, 0], knee, 0, 0);
        pen.part(K, 'rlimb', [0, -half / 2 + 0.02, 0], [B.leg.size[0] * 0.98, half + 0.1, B.leg.size[2] * 0.98], LEGS);
        footAt = child(K, [0, -(len - B.foot.size[1] / 2 - half), 0], -(swing + knee), 0, 0);
      } else {
        pen.part(L, 'rlimb', [0, -len / 2, 0], B.leg.size, LEGS);
        // the foot stays flat on the ground through a stride
        footAt = child(L, [0, -(len - B.foot.size[1] / 2), 0], seated ? 0 : -swing, 0, 0);
      }
      if (near || seated) pen.part(footAt, 'rbox', [0, 0, B.foot.z], B.foot.size, LEGS);
      feet[side > 0 ? 'l' : 'r'] = footAt;
    }
    if (seated) {
      // seated, the thighs hang from the hip joints at the waist, so the
      // seat they rest on is half a leg's depth below it: the hips come
      // down onto it and reach back up to the trunk, or there is daylight
      // under them from behind
      var deep = B.leg.size[2] / 2;
      var hipH = deep + B.hips.size[1] / 2;
      pen.part(P, 'rbox', [0, (B.hips.size[1] / 2 - deep) / 2, 0],
               [B.hips.size[0], hipH, B.hips.size[2]], LEGS);
    } else {
      pen.part(P, 'rbox', [0, B.hips.y, 0], B.hips.size, LEGS);
    }

    // ---- the trunk, the neck and the head (faceless)
    for (var s = 0; s < B.torso.length; s++) {
      pen.part(T, 'rbox', [0, B.torso[s].y, 0], B.torso[s].size, TOP);
    }
    if (near) pen.part(T, 'cyl', [0, B.neck.y, 0], B.neck.size, SKIN);
    pen.part(H, B.head.mesh, [0, B.head.y, 0], B.head.size, SKIN);
    if (inst) inst.draw(pen, T, o);

    // ---- the arms, from the shoulders
    var frames = { pelvis: P, trunk: T, head: H, top: top, arm: {}, hand: {}, foot: feet };
    var arms = [[1, o.aimL, num(o.la, 0), num(o.lx, 0.07), 'l', o.holdL, num(o.tipL, 0)],
                [-1, o.aimR, num(o.ra, 0), num(o.rx, 0.07), 'r', o.hold, num(o.tip, 0)]];
    for (var a = 0; a < 2; a++) {
      var sd = arms[a][0], sw2, roll;
      if (arms[a][1]) {
        var got = aim(sd, arms[a][1]);
        sw2 = got.swing; roll = got.roll;
      } else {
        sw2 = arms[a][2]; roll = sd * arms[a][3];
      }
      var A = child(T, [sd * B.arm.x, B.arm.y, 0], sw2, 0, roll);
      pen.part(A, 'rlimb', [0, -B.arm.size[1] / 2, 0], B.arm.size, SKIN);
      var hand = child(levelAt(point(A, [0, -B.arm.size[1] + 0.12, 0]), T), [0, 0, 0], -arms[a][6], 0, 0);
      frames.arm[arms[a][4]] = A;
      frames.hand[arms[a][4]] = hand;
      var prop = arms[a][5];
      if (prop) {
        var fn = typeof prop === 'function' ? prop : PROPS[prop];
        var po = sd > 0 ? merge(o, { propColour: o.holdColourL || o.propColour }) :
                          merge(o, { propColour: o.holdColour || o.propColour });
        if (fn) fn(pen, hand, po, sd);
      }
    }

    // ---- what they wear
    var kit = o.kit || [];
    for (var k = 0; k < kit.length; k++) {
      if (typeof kit[k] === 'function') { kit[k](pen, B, frames, o); continue; }
      var item = typeof kit[k] === 'string' ? { k: kit[k] } : kit[k];
      if (!near && item.k !== 'vest' && item.k !== 'apron' && item.k !== 'backpack') continue;
      if (KIT[item.k]) KIT[item.k](pen, B, frames, item.c);
    }
    if (o.hat) {
      var hat = typeof o.hat === 'function' ? o.hat : HATS[o.hat];
      if (hat) hat(pen, top, o);
    }
    return frames;
  }

  global.Mannequin = {
    SKIN: SKIN, TOP: TOP, LEGS: LEGS, HATS: HATS, KIT: KIT, PROPS: PROPS, PLAY: PLAY,
    draw: draw, aim: aim, place: place, shade: shade, body: body, merge: merge,
    walk: walk, run: run, idle: idle, cheer: cheer, clap: clap, wave: wave, sip: sip, talk: talk
  };
})(window);
