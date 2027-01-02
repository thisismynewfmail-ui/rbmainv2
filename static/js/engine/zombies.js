/* BLOCKHAVEN engine -- the infected of Last Light, as the rig draws them.

   Shared by the Game View (game/survival.js, which places them where the
   server says and animates what they do) and the website (the world page's
   bestiary portraits and the area dioramas in ui/thumbs.js), so a Leaper on
   the world page is the same Leaper that comes over the fence.

   Every one is the ordinary avatar rig dressed by a descriptor: the commons
   in whatever their area's people died in, the specials in their own gear,
   all of them the same green skin, two dot eyes and open O of a mouth --
   with the parts that make a special what it is (the Bloater's belly, the
   Bomber's vest, the Riot's shield, the Tank's shoulders) built on to the
   body before it is scaled to size.

   The Mannequins are the odd ones out: only the Admin Tools' Horde Horn
   calls them (app/game/admin_tools.py).  Shop-window dummies the infection
   got into -- porcelain, gloss black or tailor's beige, ball-jointed, faceless
   but for a crack the green shows through and two green pinpricks where the
   eyes would be -- and they move like stop-motion: upright, arms locked, the
   limbs jumping from pose to pose while the body glides, and the head
   snapping to a new angle now and then.

   What the commons wear goes by the place.  The first places' outfits are
   in the WARDROBE table below; a place that brings its own files hands its
   outfits over from its own script (static/js/worlds/last_light/<id>.js):

     var D = Zombies.dress, CLASSIC = D.CLASSIC;
     var shirt = D.shirt, pants = D.pants, hat = D.hat, hair = D.hair;
     Zombies.wardrobe('icederby', [
       CLASSIC,
       // the referee: black and white stripes, the whistle on its cord
       { shirt: shirt('#f2f2ee', '#f2f2ee', { stripes: 5, stripe: '#1a1a1e' }), pants: pants('#1a1a1e'),
         hat: hat([{ t: 'box', p: [0, -1.4, 0.9], s: [0.3, 0.2, 0.2], c: '#e8c83a', m: 'metal' }]) },
       ...six more...
     ]);

   (or a function handed Zombies.dress that returns the array).  Eight looks,
   the first of them CLASSIC: the server deals an infected one of eight
   (VARIANTS in app/game/worlds/infected.py), so a ninth is never seen, and
   the second, fifth and eighth are worn by women.  tools/lltests.py counts
   them as they are written: the name in single quotes, every look but
   CLASSIC starting "{ shirt:", the array's closing bracket on a line of its
   own and no other line starting with one.

   shirt(torso, arms, more)  the colours, and any of: sleeves (how far down
                             the arm, 0..1), stripe (a band at the hem),
                             stripes (that many bands of it), hood: true,
                             decal (a print on the chest), weave (the cloth,
                             printed over the whole garment)
   pants(legs, more)         length (how far down the leg, 0..1), stripe
                             (down the side), cuff (and the shoes), weave
   hat(parts)                parts { t, p, s, c, r, m, a, decal } from the
                             crown of the head, y up, z the way it faces:
                             the face is round [0, -0.6, 0.7], the chest
                             [0, -2, 0.55] -- so glasses, a beard, an apron
                             or a lanyard are "hat" parts too
   hair(parts)               parts in heads (1 = its width, height, depth)
                             from the middle of the head

   Decals and weaves are painters by name (engine/textures.js).  Prints for
   a chest: tux, chevron, logo_block, flowers.  Cloths that take the shirt's
   colour: denim, canvas, linen, knit, fur, leather, pinstripe, sp_tweed,
   lace, sequins, rivets, hivis (its bands); cloths with colours of their
   own: flannel, camo, patched_denim, jl_gingham.  (vinyl is a gramophone
   record: an oilskin wants no weave at all.)  A place can paint its own
   with Textures.registerPainter. */
(function (global) {
  'use strict';

  var M = GLX.mat;

  // ----------------------------------------------------------------- kinds
  // the server's KIND_CODES, in order
  var KINDS = ['common', 'runner', 'bloater', 'bomber', 'leaper', 'brute',
               'spitter', 'screamer', 'riot', 'captain', 'hive', 'mite', 'ronin',
               'burrower', 'tank', 'mannequin'];
  var NAMES = {
    common: 'Infected', runner: 'Runner', bloater: 'Bloater', bomber: 'Bomber',
    leaper: 'Leaper', brute: 'Brute', spitter: 'Spitter', screamer: 'Screamer',
    riot: 'Riot', captain: 'Plague Captain', hive: 'Hive', mite: 'Mite',
    ronin: 'Ronin', burrower: 'Burrower', tank: 'Tank', mannequin: 'Mannequin'
  };
  // hit boxes (w, h, d), matching app/game/worlds/infected.py, for tracers
  var BOX = {
    common: [3.0, 5.4, 2.0], runner: [3.0, 5.4, 2.0], bloater: [4.6, 5.8, 3.8],
    bomber: [3.0, 5.4, 2.2], leaper: [3.0, 4.8, 2.2], brute: [4.8, 7.2, 3.6],
    spitter: [2.8, 6.0, 2.0], screamer: [2.8, 5.6, 2.0], riot: [3.6, 5.9, 2.6],
    captain: [3.2, 6.4, 2.2], hive: [4.4, 6.0, 3.6], mite: [1.6, 1.8, 1.6],
    ronin: [3.0, 5.8, 2.2], burrower: [3.0, 5.4, 2.2], tank: [6.4, 9.0, 4.6],
    mannequin: [3.0, 5.4, 2.0]
  };
  var SCALE = { brute: 1.32, tank: 1.68, bloater: 1.06, spitter: 1.1, captain: 1.08 };
  // animation codes and flag bits on the wire
  var A = { WALK: 0, RUN: 1, ATTACK: 2, LEAP: 3, SCREAM: 4, STUN: 5, CLIMB: 6,
            THROW: 7, RISE: 8, PIN: 9, CHARGE: 10, SPIT: 11, BURROW: 12,
            GUARD: 13, SLAM: 14 };
  var F = { ENRAGED: 1, HIDDEN: 2, GUARD: 4, FUSE: 8, CHARGING: 16, PINNING: 32,
            STUNNED: 64, LURED: 128 };

  // --------------------------------------------------------------- looks
  /* The face every one of them shares: two dots for eyes and a mouth hung
     open in an O, with a string of drool off the lip.  Specials get their
     own eyes; the mouth is the family resemblance. */
  function zombieFace(eyes, mouth, extra) {
    var shapes = [
      { k: 'ellipse', x: -0.22, y: -0.14, w: 0.13, h: 0.13, c: eyes || '#141414' },
      { k: 'ellipse', x: 0.22, y: -0.16, w: 0.12, h: 0.12, c: eyes || '#141414' },
      { k: 'ellipse', x: 0.0, y: 0.18, w: 0.26, h: 0.3, c: '#141414' },
      { k: 'ellipse', x: 0.0, y: 0.2, w: 0.15, h: 0.18, c: mouth || '#5a1414' },
      { k: 'rect', x: 0.07, y: 0.37, w: 0.05, h: 0.16, c: '#d8f0b8' },
      { k: 'ellipse', x: 0.07, y: 0.46, w: 0.08, h: 0.07, c: '#d8f0b8' }
    ];
    return shapes.concat(extra || []);
  }
  var FACE_COMMON = zombieFace();
  var FACE_RED = zombieFace('#c81e1e', '#3a0808');
  var FACE_GLOW = zombieFace('#b6ff4a', '#2a4a08');

  function shirt(torso, arms, extra) {
    var data = { torso: torso, arms: arms === undefined ? torso : arms };
    for (var k in (extra || {})) data[k] = extra[k];
    return { data: data };
  }
  function pants(legs, extra) {
    var data = { legs: legs };
    for (var k in (extra || {})) data[k] = extra[k];
    return { data: data };
  }
  function hat(parts) { return { data: { parts: parts } }; }
  function hair(parts) { return { data: { parts: parts } }; }

  var SKINS = ['#6fae55', '#7fb069', '#5f9a4c', '#86b86a', '#6c9f68', '#79a84e'];
  var CLASSIC = { shirt: shirt('#7a5230', '#7a5230', { sleeves: 0.55 }),
                  pants: pants('#3f63a8') };

  /* What the commons died in, area by area.  Variant 0 is everywhere the
     classic: brown shirt, blue trousers. */
  var WARDROBE = {
    town: [
      CLASSIC,
      { shirt: shirt('#b8382e', '#b8382e', { weave: 'flannel' }), pants: pants('#2f4f8a') },
      { shirt: shirt('#e8e8e2', '#e8e8e2', { decal: 'tux' }), pants: pants('#4a4f58') },
      { shirt: shirt('#8fb8dc', '#8fb8dc', { sleeves: 0.4 }), pants: pants('#24345a', { length: 0.55 }),
        hat: hat([{ t: 'cyl', p: [0, 0.2, 0], s: [1.6, 0.4, 1.6], c: '#24345a' },
                  { t: 'box', p: [0, 0.08, 0.86], s: [1.3, 0.12, 0.7], c: '#1b2440' }]) },
      { shirt: shirt('#f2f2ee', '#f2f2ee', { stripe: '#c83a2a' }), pants: pants('#3a3a3a') },
      { shirt: shirt('#1f2f4a', '#1f2f4a', { decal: 'chevron' }), pants: pants('#1f2f4a'),
        hat: hat([{ t: 'cyl', p: [0, 0.22, 0], s: [1.64, 0.44, 1.64], c: '#1b2440' },
                  { t: 'box', p: [0, 0.06, 0.9], s: [1.4, 0.1, 0.6], c: '#111111' },
                  { t: 'box', p: [0, 0.32, 0.8], s: [0.3, 0.3, 0.06], c: '#d8b84a' }]) },
      { shirt: shirt('#5a5f6a', '#5a5f6a', { hood: true }), pants: pants('#26282c') },
      { shirt: shirt('#c8a060', '#7a5230', { sleeves: 0.3 }), pants: pants('#3f63a8', { cuff: '#2a3f6a' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.3, 0.12, 2.0], c: '#c8a860' },
                  { t: 'cyl', p: [0, 0.48, 0], s: [1.32, 0.8, 1.32], c: '#d8b870' }]) }
    ],
    hospital: [
      CLASSIC,
      { shirt: shirt('#a8c8e0', '#a8c8e0', { sleeves: 0.2, weave: 'canvas' }), pants: pants('#a8c8e0', { length: 0.4 }) },
      { shirt: shirt('#e890b0', '#e890b0', { sleeves: 0.3 }), pants: pants('#e890b0'),
        hat: hat([{ t: 'box', p: [0, 0.16, 0.2], s: [1.2, 0.32, 0.8], c: '#f4f4f4' },
                  { t: 'box', p: [0, 0.18, 0.61], s: [0.3, 0.12, 0.02], c: '#d02020' }]) },
      { shirt: shirt('#f4f4f4', '#f4f4f4', { stripe: '#d8d8d8' }), pants: pants('#3aa0a0') },
      { shirt: shirt('#5aa070', '#5aa070', { sleeves: 0.3 }), pants: pants('#5aa070'),
        hat: hat([{ t: 'sph', p: [0, 0.2, 0], s: [1.6, 0.9, 1.6], c: '#5aa070' }]) },
      { shirt: shirt('#2a3a5a', '#2a3a5a', { decal: 'chevron' }), pants: pants('#20283a') },
      { shirt: shirt('#e8f21a', '#2a3a5a', { stripe: '#c8cbcd', weave: 'hivis' }), pants: pants('#2a3a5a') },
      { shirt: shirt('#8a8f94', '#8a8f94', { sleeves: 0.4 }), pants: pants('#4a4f58', { cuff: '#2a2f38' }) }
    ],
    docks: [
      CLASSIC,
      { shirt: shirt('#e9f21a', '#d7c59a', { sleeves: 0.0, stripe: '#c8cbcd', weave: 'hivis' }),
        pants: pants('#3a3f46'),
        hat: hat([{ t: 'sph', p: [0, 0.34, 0], s: [1.62, 1.18, 1.62], c: '#f2b01e' },
                  { t: 'box', p: [0, 0.12, 0.86], s: [1.35, 0.14, 0.7], c: '#f2b01e' }]) },
      { shirt: shirt('#f2f3f3', '#f2f3f3', { stripes: 5, stripe: '#1f3a6a' }), pants: pants('#1f3a6a'),
        hat: hat([{ t: 'cyl', p: [0, 0.18, 0], s: [1.56, 0.36, 1.56], c: '#f2f3f3' },
                  { t: 'cyl', p: [0, 0.04, 0], s: [1.62, 0.1, 1.62], c: '#1f3a6a' }]) },
      { shirt: shirt('#e8c81a', '#e8c81a', { hood: true }), pants: pants('#e8c81a') },
      { shirt: shirt('#3a5a7a', '#3a5a7a', { sleeves: 0.55 }), pants: pants('#3a5a7a', { cuff: '#24384c' }) },
      { shirt: shirt('#6a2a2a', '#6a2a2a', { weave: 'knit' }), pants: pants('#2a2f38'),
        hat: hat([{ t: 'sph', p: [0, 0.22, 0], s: [1.58, 1.0, 1.58], c: '#2a2f38', decal: 'knit' }]) },
      { shirt: shirt('#f4f4f0', '#f4f4f0', { sleeves: 0.3 }), pants: pants('#3a3f46', { length: 0.6 }) },
      { shirt: shirt('#4a5a34', '#4a5a34', { sleeves: 0.6 }), pants: pants('#5a4a34') }
    ],
    camp: [
      CLASSIC,
      { shirt: shirt('#e8782a', '#e8782a', { sleeves: 0.4, decal: 'logo_block' }), pants: pants('#b8a070', { length: 0.5 }) },
      { shirt: shirt('#3a7a3a', '#3a7a3a', { sleeves: 0.35 }), pants: pants('#5a4a34', { length: 0.5 }),
        hat: hat([{ t: 'sph', p: [0, 0.28, 0], s: [1.6, 1.0, 1.6], c: '#3a7a3a' },
                  { t: 'box', p: [0, 0.07, 0.9], s: [1.4, 0.14, 0.86], c: '#2a5a2a' }]) },
      { shirt: shirt('#c8b880', '#c8b880', { sleeves: 0.5, stripe: '#c83a2a' }), pants: pants('#8a7a50', { length: 0.55 }) },
      { shirt: shirt('#d82a2a', '#d82a2a', { sleeves: 0.0 }), pants: pants('#d82a2a', { length: 0.35 }) },
      { shirt: shirt('#4a6a3a', '#4a6a3a', { decal: 'chevron' }), pants: pants('#4a5a3a'),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.3, 0.12, 2.3], c: '#7a6a3a' },
                  { t: 'cyl', p: [0, 0.48, 0], s: [1.3, 0.8, 1.3], c: '#8a7a4a' }]) },
      { shirt: shirt('#2a6aa8', '#2a6aa8', { hood: true, weave: 'canvas' }), pants: pants('#3a3a3a') },
      { shirt: shirt('#f2f2f2', '#f2f2f2', { sleeves: 0.3, decal: 'flowers' }), pants: pants('#3f63a8', { length: 0.5 }) }
    ],
    // Starlite Drive-In: the late show's crowd and the people who ran it
    drivein: [
      CLASSIC,
      { shirt: shirt('#1b1b1b', '#1b1b1b', { weave: 'leather' }), pants: pants('#2a3a5a', { weave: 'denim' }),
        hair: hair([{ p: [0, 0.36, 0.14], s: [1.08, 0.52, 1.12], c: '#141414' }]) },
      { shirt: shirt('#e890b0', '#f2f2ee', { sleeves: 0.3, stripe: '#f2f2ee' }), pants: pants('#e890b0', { length: 0.45 }),
        hat: hat([{ t: 'box', p: [0, 0.2, 0], s: [1.5, 0.4, 1.0], c: '#f2f2ee' },
                  { t: 'box', p: [0, 0.22, 0.52], s: [0.5, 0.2, 0.02], c: '#e83a5a' }]) },
      { shirt: shirt('#c43a32', '#f2f2ee', { decal: 'letter_R' }), pants: pants('#c8b890') },
      { shirt: shirt('#8a1a2a', '#8a1a2a', { stripe: '#d8b84a', decal: 'tux' }), pants: pants('#1b1b1b', { stripe: '#d8b84a' }),
        hat: hat([{ t: 'cyl', p: [0, 0.24, 0], s: [1.2, 0.5, 1.2], c: '#8a1a2a' },
                  { t: 'cyl', p: [0, 0.02, 0], s: [1.24, 0.08, 1.24], c: '#d8b84a' }]) },
      { shirt: shirt('#f2f2ee', '#f2f2ee', { weave: 'popcorn_stripes', sleeves: 0.3 }), pants: pants('#c43a32'),
        hat: hat([{ t: 'box', p: [0, 0.2, 0], s: [1.5, 0.4, 1.0], c: '#f2f2ee' }]) },
      { shirt: shirt('#f2f2ee', '#f2f2ee', { sleeves: 0.25 }), pants: pants('#e890b0', { length: 0.55 }),
        hair: hair([{ p: [0, 0.34, -0.06], s: [1.08, 0.46, 1.06], c: '#8a5a2a' },
                    { p: [0, 0.08, -0.62], s: [0.36, 0.9, 0.36], c: '#8a5a2a' }]) },
      { shirt: shirt('#3a5a8a', '#3a5a8a', { weave: 'flannel' }), pants: pants('#2f4f7a', { weave: 'denim' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.4, 0.12, 2.4], c: '#d8c070' },
                  { t: 'cyl', p: [0, 0.44, 0], s: [1.3, 0.7, 1.3], c: '#d8c070' },
                  { t: 'cyl', p: [0, 0.22, 0], s: [1.34, 0.14, 1.34], c: '#8a3a2a' }]) }
    ],
    // Harrow County Zoo: keepers, the last day's visitors, the mascot
    zoo: [
      CLASSIC,
      { shirt: shirt('#b8a070', '#b8a070', { sleeves: 0.4, decal: 'logo_block' }), pants: pants('#6a5a3a', { length: 0.55 }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.3, 0.12, 2.3], c: '#c8b080' },
                  { t: 'sph', p: [0, 0.4, 0], s: [1.5, 0.9, 1.5], c: '#c8b080' }]) },
      { shirt: shirt('#3ab0b0', '#3ab0b0', { sleeves: 0.3, decal: 'flowers' }), pants: pants('#e8e0c8', { length: 0.5 }),
        hat: hat([{ t: 'box', p: [0, 0.16, 0], s: [1.64, 0.3, 1.64], c: '#e8503a' },
                  { t: 'box', p: [0, 0.05, 0.98], s: [1.4, 0.1, 0.7], c: '#e8503a' }]) },
      { shirt: shirt('#d8a050', '#d8a050', { weave: 'fur' }), pants: pants('#d8a050', { weave: 'fur' }),
        hat: hat([{ t: 'sph', p: [0, 0.1, -0.2], s: [2.6, 2.5, 2.0], c: '#8a4a1a' },
                  { t: 'box', p: [0.55, 0.85, 0.3], s: [0.5, 0.5, 0.2], c: '#d8a050' },
                  { t: 'box', p: [-0.55, 0.85, 0.3], s: [0.5, 0.5, 0.2], c: '#d8a050' }]) },
      { shirt: shirt('#3aa0a0', '#3aa0a0', { sleeves: 0.3 }), pants: pants('#3aa0a0'),
        hat: hat([{ t: 'sph', p: [0, 0.25, 0], s: [1.62, 0.8, 1.62], c: '#3aa0a0' }]) },
      { shirt: shirt('#f2f2ee', '#f2f2ee', { stripe: '#e890b0' }), pants: pants('#e890b0'),
        hat: hat([{ t: 'box', p: [0, 0.2, 0], s: [1.5, 0.4, 1.0], c: '#f2f2ee' },
                  { t: 'box', p: [0, 0.22, 0.52], s: [1.0, 0.16, 0.02], c: '#e890b0' }]) },
      { shirt: shirt('#3a7a4a', '#3a7a4a', { sleeves: 0.35, decal: 'logo_block' }), pants: pants('#2a2f38') },
      { shirt: shirt('#6a7a4a', '#6a7a4a', { weave: 'camo' }), pants: pants('#4a5a34', { weave: 'camo' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.2, 0.12, 2.2], c: '#5a6a3a' },
                  { t: 'cyl', p: [0, 0.4, 0], s: [1.3, 0.6, 1.3], c: '#5a6a3a' }]) }
    ],
    // Harrow Point Aquarium: aquarists, divers, the night's last visitors
    aquarium: [
      CLASSIC,
      { shirt: shirt('#1a1d24', '#1a1d24', { stripe: '#3ab8e8' }), pants: pants('#1a1d24') },
      { shirt: shirt('#f2c83a', '#f2c83a', { hood: true, weave: 'vinyl' }), pants: pants('#3a5a8a', { weave: 'denim' }) },
      { shirt: shirt('#2a8a9a', '#2a8a9a', { sleeves: 0.35, decal: 'logo_block' }), pants: pants('#e8e0c8') },
      { shirt: shirt('#1a1d24', '#e8783a', { stripe: '#e8783a' }), pants: pants('#1a1d24'),
        hat: hat([{ t: 'box', p: [0, -0.3, 0.84], s: [1.3, 0.6, 0.2], c: '#3a8ac8', a: 0.6 },
                  { t: 'box', p: [0, -0.3, 0.0], s: [1.66, 0.3, 1.66], c: '#1a1d24' }]) },
      { shirt: shirt('#e8c81a', '#e8c81a', { weave: 'vinyl' }), pants: pants('#e8c81a'),
        hat: hat([{ t: 'cyl', p: [0, 0.1, -0.1], s: [2.0, 0.14, 2.2], c: '#e8c81a' },
                  { t: 'sph', p: [0, 0.34, 0], s: [1.6, 0.9, 1.6], c: '#e8c81a' }]) },
      { shirt: shirt('#3a8ac8', '#3a8ac8', { sleeves: 0.3 }), pants: pants('#2a2f38', { length: 0.6 }),
        hat: hat([{ t: 'sph', p: [0, 0.3, 0], s: [1.7, 1.1, 1.8], c: '#7a8a9a' },
                  { t: 'box', p: [0, 1.0, -0.1], s: [0.2, 0.9, 0.8], c: '#7a8a9a' },
                  { t: 'box', p: [0, 0.0, 0.9], s: [1.3, 0.3, 0.2], c: '#f2f2f2' }]) },
      { shirt: shirt('#f2f2f2', '#f2f2f2', { decal: 'tux' }), pants: pants('#4a4f58') }
    ],
    // Silver Screen Studios: the cast, in costume, and the crew
    backlot: [
      CLASSIC,
      { shirt: shirt('#a8784a', '#c8a878', { weave: 'leather' }), pants: pants('#3a5a8a', { weave: 'denim' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.6, 0.14, 2.6], c: '#5a3a22' },
                  { t: 'cyl', p: [0, 0.5, 0], s: [1.4, 0.8, 1.4], c: '#5a3a22' }]) },
      { shirt: shirt('#9aa0a6', '#9aa0a6', { weave: 'rivets' }), pants: pants('#7a8086'),
        hat: hat([{ t: 'sph', p: [0, 0.2, 0], s: [1.8, 1.6, 1.8], c: '#9aa0a6', m: 'metal' },
                  { t: 'box', p: [0, -0.2, 0.86], s: [1.2, 0.3, 0.1], c: '#141414' },
                  { t: 'box', p: [0, 0.95, 0], s: [0.3, 0.8, 1.4], c: '#c43a32' }]) },
      { shirt: shirt('#f2f2ee', '#f2f2ee', { stripes: 4, stripe: '#c43a32' }), pants: pants('#2a2a3a'),
        hat: hat([{ t: 'cyl', p: [0, 0.2, 0], s: [2.2, 0.3, 2.2], c: '#1a1a1a' },
                  { t: 'cyl', p: [0, 0.5, 0], s: [1.5, 0.5, 1.5], c: '#1a1a1a' },
                  { t: 'box', p: [0, 0.5, 0.8], s: [0.5, 0.4, 0.06], c: '#f2f2ee' }]) },
      { shirt: shirt('#f2f2f2', '#f2f2f2', { decal: 'chevron' }), pants: pants('#f2f2f2'),
        hat: hat([{ t: 'sph', p: [0, -0.3, 0], s: [2.2, 2.2, 2.2], c: '#cfe8ff', a: 0.35 },
                  { t: 'cyl', p: [0, -1.25, 0], s: [1.9, 0.3, 1.9], c: '#c8c8c8' }]) },
      { shirt: shirt('#1a1a1e', '#1a1a1e', { weave: 'fur' }), pants: pants('#1a1a1e', { weave: 'fur' }),
        hat: hat([{ t: 'sph', p: [0, 0.5, -0.2], s: [1.7, 1.1, 1.6], c: '#1a1a1e' },
                  { t: 'box', p: [0, 0.6, 0.5], s: [1.4, 0.3, 0.3], c: '#0a0a0e' }]) },
      { shirt: shirt('#2a2a3a', '#2a2a3a', { weave: 'pinstripe', decal: 'tux' }), pants: pants('#2a2a3a', { weave: 'pinstripe' }),
        hat: hat([{ t: 'cyl', p: [0, 0.12, 0], s: [2.2, 0.12, 2.2], c: '#3a3a3a' },
                  { t: 'cyl', p: [0, 0.42, 0], s: [1.4, 0.6, 1.4], c: '#3a3a3a' },
                  { t: 'cyl', p: [0, 0.24, 0], s: [1.44, 0.16, 1.44], c: '#1a1a1a' }]) },
      { shirt: shirt('#1a1a1a', '#1a1a1a', { sleeves: 0.35, decal: 'logo_block' }), pants: pants('#3a3a3a', { length: 0.6 }),
        hat: hat([{ t: 'sph', p: [0, 0.28, 0], s: [1.6, 1.0, 1.6], c: '#1a1a1a' },
                  { t: 'box', p: [0, 0.07, 0.9], s: [1.4, 0.14, 0.86], c: '#1a1a1a' }]) }
    ],
    // Harrow County Fair: farmers, 4-H kids, carnies, the dairy princess,
    // and the prize pig's mascot suit
    fair: [
      CLASSIC,
      { shirt: shirt('#b8382e', '#b8382e', { weave: 'flannel' }), pants: pants('#3a5a8a', { weave: 'patched_denim' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.5, 0.12, 2.5], c: '#e0c878' },
                  { t: 'cyl', p: [0, 0.42, 0], s: [1.36, 0.66, 1.36], c: '#e0c878' },
                  { t: 'cyl', p: [0, 0.22, 0], s: [1.4, 0.14, 1.4], c: '#3a5a2a' }]) },
      { shirt: shirt('#f2ece0', '#f2ece0', { sleeves: 0.3, decal: 'logo_block' }), pants: pants('#2a5a3a'),
        hat: hat([{ t: 'box', p: [0, 0.16, 0], s: [1.64, 0.3, 1.64], c: '#2a7a3a' },
                  { t: 'box', p: [0, 0.05, 0.98], s: [1.4, 0.1, 0.7], c: '#2a7a3a' }]) },
      { shirt: shirt('#c43a32', '#f2ece0', { weave: 'bigtop_stripes', sleeves: 0.3 }), pants: pants('#1b1b1b'),
        hair: hair([{ p: [0, 0.36, 0.1], s: [1.08, 0.5, 1.12], c: '#3a2a1a' }]) },
      { shirt: shirt('#e8e0cc', '#e8e0cc', { weave: 'jl_gingham', sleeves: 0.35 }), pants: pants('#2a3a5a'),
        hair: hair([{ p: [0, 0.34, -0.06], s: [1.08, 0.46, 1.06], c: '#c8a060' },
                    { p: [0, 0.6, -0.5], s: [0.6, 0.6, 0.6], c: '#c8a060' }]) },
      { shirt: shirt('#f2f2f6', '#f2f2f6', { sleeves: 0.3, stripe: '#3a5ae8' }), pants: pants('#f2f2f6', { length: 0.5 }),
        hat: hat([{ t: 'box', p: [0, 0.34, 0], s: [1.2, 0.2, 0.2], c: '#d8b84a', m: 'metal' },
                  { t: 'box', p: [0, 0.5, 0.06], s: [0.3, 0.4, 0.1], c: '#d8b84a', m: 'metal' },
                  { t: 'box', p: [0, 0.6, 0.1], s: [0.16, 0.16, 0.06], c: '#3a5ae8' }]),
        hair: hair([{ p: [0, 0.32, -0.08], s: [1.1, 0.5, 1.1], c: '#e8d070' },
                    { p: [0, -0.2, -0.56], s: [1.0, 1.2, 0.3], c: '#e8d070' }]) },
      { shirt: shirt('#3a5a8a', '#3a5a8a', { weave: 'ea24_flannel' }), pants: pants('#2f4f7a', { weave: 'denim' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.7, 0.12, 2.3], c: '#6a4a2a' },
                  { t: 'cyl', p: [0, 0.46, 0], s: [1.3, 0.74, 1.3], c: '#6a4a2a' },
                  { t: 'cyl', p: [0, 0.2, 0], s: [1.34, 0.12, 1.34], c: '#2a1a0a' }]) },
      { shirt: shirt('#f2b0b0', '#f2b0b0', { weave: 'fur' }), pants: pants('#f2b0b0', { weave: 'fur' }),
        hat: hat([{ t: 'sph', p: [0, 0.1, -0.1], s: [2.3, 2.2, 2.1], c: '#f2b0b0' },
                  { t: 'cyl', p: [0, -0.1, 1.0], s: [0.8, 0.5, 0.8], c: '#e88a8a', r: [1.5708, 0, 0] },
                  { t: 'box', p: [0.6, 1.0, 0.2], s: [0.5, 0.5, 0.2], c: '#e88a8a' },
                  { t: 'box', p: [-0.6, 1.0, 0.2], s: [0.5, 0.5, 0.2], c: '#e88a8a' }]) }
    ],
    // Redwater Cranberry Bogs: the harvest crew in their waders and
    // slickers, the beekeeper, the Cranberry Queen, the festival's berry
    bogs: [
      CLASSIC,
      { shirt: shirt('#b8382e', '#b8382e', { weave: 'flannel' }), pants: pants('#2a4a2a', { weave: 'vinyl' }),
        hat: hat([{ t: 'box', p: [0, 0.16, 0], s: [1.64, 0.3, 1.64], c: '#2a4a2a' },
                  { t: 'box', p: [0, 0.05, 0.98], s: [1.4, 0.1, 0.7], c: '#2a4a2a' }]) },
      { shirt: shirt('#f2c81a', '#f2c81a', { hood: true, weave: 'vinyl' }), pants: pants('#2a4a2a', { weave: 'vinyl' }),
        hat: hat([{ t: 'cyl', p: [0, 0.12, -0.2], s: [2.3, 0.14, 2.6], c: '#f2c81a' },
                  { t: 'sph', p: [0, 0.4, 0], s: [1.6, 0.9, 1.6], c: '#f2c81a' }]) },
      { shirt: shirt('#e8e8e0', '#e8e8e0', { weave: 'canvas' }), pants: pants('#e8e8e0', { weave: 'canvas' }),
        hat: hat([{ t: 'cyl', p: [0, 0.14, 0], s: [2.6, 0.12, 2.6], c: '#e8e8e0' },
                  { t: 'cyl', p: [0, 0.5, 0], s: [1.5, 0.8, 1.5], c: '#e8e8e0' },
                  { t: 'cyl', p: [0, -0.5, 0], s: [2.3, 1.2, 2.3], c: '#2a2a2a', a: 0.45 }]) },
      { shirt: shirt('#a8182a', '#f2f2ee', { stripe: '#f2f2ee', sleeves: 0.3 }), pants: pants('#a8182a', { length: 0.6 }),
        hat: hat([{ t: 'box', p: [0, 0.34, 0], s: [1.2, 0.2, 0.2], c: '#d8b84a', m: 'metal' },
                  { t: 'box', p: [0, 0.5, 0.06], s: [0.3, 0.4, 0.1], c: '#d8b84a', m: 'metal' },
                  { t: 'sph', p: [0, 0.6, 0.12], s: [0.24, 0.24, 0.12], c: '#c81a2a' }]),
        hair: hair([{ p: [0, 0.32, -0.08], s: [1.1, 0.5, 1.1], c: '#3a2014' },
                    { p: [0, -0.2, -0.56], s: [1.0, 1.2, 0.3], c: '#3a2014' }]) },
      { shirt: shirt('#2a3a5a', '#2a3a5a', { weave: 'denim' }), pants: pants('#3a3a3a', { weave: 'vinyl' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.6, 0.14, 2.6], c: '#3a3a2a' },
                  { t: 'cyl', p: [0, 0.48, 0], s: [1.4, 0.8, 1.4], c: '#3a3a2a' }]) },
      { shirt: shirt('#e8a81a', '#2a3a5a', { stripe: '#c8cbcd', weave: 'hivis' }), pants: pants('#2a3a5a') },
      { shirt: shirt('#b81a2e', '#b81a2e', { sleeves: 0.0 }), pants: pants('#2a4a2a'),
        hat: hat([{ t: 'sph', p: [0, -0.4, 0], s: [3.2, 3.0, 3.0], c: '#b81a2e' },
                  { t: 'box', p: [0, 1.25, 0], s: [0.3, 0.6, 0.3], c: '#5a3a1a' },
                  { t: 'box', p: [0.35, 1.3, 0], s: [0.7, 0.12, 0.4], c: '#3a7a3a' }]) }
    ],
    // Kettle Falls Mill: the mill girls and the loom fixers, the overseer,
    // the paymaster, the engineer off the train, a doffer boy, the owner
    mill: [
      CLASSIC,
      { shirt: shirt('#e8e0cc', '#4a3a5a', { weave: 'linen' }), pants: pants('#4a3a5a'),
        hair: hair([{ p: [0, 0.34, -0.06], s: [1.08, 0.46, 1.06], c: '#5a3a22' },
                    { p: [0, 0.55, -0.55], s: [0.6, 0.6, 0.6], c: '#5a3a22' }]) },
      { shirt: shirt('#3a4a6a', '#3a4a6a', { weave: 'denim' }), pants: pants('#3a4a6a', { weave: 'denim' }),
        hat: hat([{ t: 'box', p: [0, 0.14, 0], s: [1.66, 0.28, 1.66], c: '#4a4a44' },
                  { t: 'box', p: [0, 0.06, 0.95], s: [1.3, 0.1, 0.5], c: '#4a4a44' }]) },
      { shirt: shirt('#5a4a3a', '#e8e0cc', { decal: 'tux' }), pants: pants('#3a3a3a'),
        hat: hat([{ t: 'cyl', p: [0, 0.08, 0], s: [2.2, 0.12, 2.2], c: '#1a1a1a' },
                  { t: 'sph', p: [0, 0.36, 0], s: [1.6, 1.0, 1.6], c: '#1a1a1a' }]) },
      { shirt: shirt('#e8e0cc', '#e8e0cc', { sleeves: 0.5 }), pants: pants('#2a2a2a'),
        hat: hat([{ t: 'box', p: [0, 0.0, 0.7], s: [1.4, 0.1, 0.9], c: '#3a8a4a', a: 0.6 },
                  { t: 'box', p: [0, 0.05, 0.0], s: [1.66, 0.2, 1.66], c: '#2a2a2a' }]) },
      { shirt: shirt('#3a4a6a', '#3a4a6a', { weave: 'xm_hickory' }), pants: pants('#3a4a6a', { weave: 'xm_hickory' }),
        hat: hat([{ t: 'cyl', p: [0, 0.3, 0], s: [1.6, 0.7, 1.6], c: '#5a6a8a' },
                  { t: 'box', p: [0, 0.06, 0.9], s: [1.3, 0.1, 0.6], c: '#2a2a2a' }]) },
      { shirt: shirt('#8a6a4a', '#8a6a4a', { sleeves: 0.4 }), pants: pants('#4a4a3a', { length: 0.6 }),
        hat: hat([{ t: 'cyl', p: [0, 0.16, 0], s: [1.9, 0.3, 1.9], c: '#6a5a4a' },
                  { t: 'box', p: [0, 0.06, 0.9], s: [1.2, 0.1, 0.6], c: '#6a5a4a' }]) },
      { shirt: shirt('#1a1a1e', '#1a1a1e', { decal: 'tux' }), pants: pants('#2a2a2e', { weave: 'pinstripe' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.2, 0.12, 2.2], c: '#141414' },
                  { t: 'cyl', p: [0, 0.75, 0], s: [1.4, 1.4, 1.4], c: '#141414' },
                  { t: 'cyl', p: [0, 0.2, 0], s: [1.44, 0.16, 1.44], c: '#5a1a1a' }]) }
    ],
    // Launch Complex 9: launch control in shirtsleeves and ties, the
    // astronauts suited up, the pad crews, security, the press
    launchpad: [
      CLASSIC,
      { shirt: shirt('#f2f2f2', '#f2f2f2', { sleeves: 0.35, decal: 'tux' }), pants: pants('#2a2a30'),
        hair: hair([{ p: [0, 0.36, 0.1], s: [1.08, 0.4, 1.12], c: '#2a2014' }]) },
      { shirt: shirt('#c8ccd2', '#c8ccd2', { weave: 'ea25_foil' }), pants: pants('#c8ccd2', { weave: 'ea25_foil' }),
        hat: hat([{ t: 'sph', p: [0, -0.3, 0], s: [2.2, 2.2, 2.2], c: '#cfe8ff', a: 0.35 },
                  { t: 'cyl', p: [0, -1.25, 0], s: [1.9, 0.3, 1.9], c: '#c8ccd2' }]) },
      { shirt: shirt('#e8e8e4', '#e8e8e4', { weave: 'canvas' }), pants: pants('#e8e8e4', { weave: 'canvas' }),
        hat: hat([{ t: 'sph', p: [0, 0.2, 0], s: [1.7, 1.0, 1.7], c: '#f2f2f2' },
                  { t: 'box', p: [0, 0.02, 0.84], s: [1.3, 0.1, 0.4], c: '#f2f2f2' }]) },
      { shirt: shirt('#2a3a6a', '#2a3a6a', { decal: 'logo_block' }), pants: pants('#1a2a4a'),
        hat: hat([{ t: 'box', p: [0, 0.18, 0], s: [1.66, 0.36, 1.66], c: '#1a2a4a' },
                  { t: 'box', p: [0, 0.05, 0.98], s: [1.4, 0.1, 0.6], c: '#1a1a1a' }]) },
      { shirt: shirt('#8a7a5a', '#8a7a5a', { weave: 'ea25_houndstooth' }), pants: pants('#4a4a44'),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [2.2, 0.12, 2.2], c: '#5a4a3a' },
                  { t: 'cyl', p: [0, 0.42, 0], s: [1.4, 0.6, 1.4], c: '#5a4a3a' },
                  { t: 'cyl', p: [0, 0.22, 0], s: [1.44, 0.14, 1.44], c: '#2a2a2a' }]) },
      { shirt: shirt('#e86a2a', '#e86a2a', { weave: 'hivis', stripe: '#c8cbcd' }), pants: pants('#3a3a3a'),
        hat: hat([{ t: 'sph', p: [0, 0.2, 0], s: [1.7, 1.0, 1.7], c: '#e8c81a' }]) },
      { shirt: shirt('#f2f2f2', '#f2f2f2', { sleeves: 0.35 }), pants: pants('#5a5a5a'),
        hat: hat([{ t: 'box', p: [0.42, -0.1, 0.84], s: [0.6, 0.4, 0.08], c: '#1a1a1a' },
                  { t: 'box', p: [-0.42, -0.1, 0.84], s: [0.6, 0.4, 0.08], c: '#1a1a1a' },
                  { t: 'box', p: [0, -0.02, 0.84], s: [0.3, 0.1, 0.08], c: '#1a1a1a' }]),
        hair: hair([{ p: [0, 0.38, 0.0], s: [1.08, 0.36, 1.08], c: '#3a2a1a' }]) }
    ],
    // The Underneath: the floodworks' crews in waders and headlamps, the
    // night watchman, commuters off the last train, the camp's people,
    // the urban explorers who came down to look
    cistern: [
      CLASSIC,
      { shirt: shirt('#e8c81a', '#2a3a5a', { stripe: '#c8cbcd', weave: 'hivis' }), pants: pants('#2a4a2a', { weave: 'vinyl' }),
        hat: hat([{ t: 'sph', p: [0, 0.2, 0], s: [1.7, 1.0, 1.7], c: '#f2f2f2' },
                  { t: 'box', p: [0, 0.2, 0.86], s: [0.5, 0.36, 0.2], c: '#fff2b0', m: 'neon' }]) },
      { shirt: shirt('#2a3040', '#2a3040', { decal: 'logo_block' }), pants: pants('#2a3040'),
        hat: hat([{ t: 'box', p: [0, 0.14, 0], s: [1.66, 0.28, 1.66], c: '#1a2030' },
                  { t: 'box', p: [0, 0.06, 0.95], s: [1.3, 0.1, 0.5], c: '#1a1a1a' }]) },
      { shirt: shirt('#8a7a5a', '#8a7a5a', { weave: 'ea25_houndstooth' }), pants: pants('#3a3a40'),
        hair: hair([{ p: [0, 0.36, 0.06], s: [1.08, 0.46, 1.1], c: '#2a2014' }]) },
      { shirt: shirt('#5a4a3a', '#4a5a3a', { weave: 'patched_denim' }), pants: pants('#3a3a2a', { weave: 'patched_denim' }),
        hat: hat([{ t: 'sph', p: [0, 0.3, 0], s: [1.66, 0.9, 1.66], c: '#8a2a24' }]) },
      { shirt: shirt('#2a2a2e', '#2a2a2e', { hood: true, weave: 'canvas' }), pants: pants('#3a3a3a'),
        hat: hat([{ t: 'box', p: [0, 0.2, 0.86], s: [0.5, 0.36, 0.2], c: '#fff2b0', m: 'neon' },
                  { t: 'box', p: [0, 0.2, 0.0], s: [1.7, 0.2, 1.7], c: '#1a1a1a' }]) },
      { shirt: shirt('#3a3a5a', '#3a3a5a', { decal: 'tux' }), pants: pants('#2a2a3a'),
        hat: hat([{ t: 'cyl', p: [0, 0.24, 0], s: [1.7, 0.5, 1.7], c: '#2a2a3a' },
                  { t: 'box', p: [0, 0.06, 0.92], s: [1.3, 0.1, 0.5], c: '#1a1a1a' },
                  { t: 'box', p: [0, 0.3, 0.86], s: [0.5, 0.2, 0.04], c: '#c8a83a', m: 'metal' }]) },
      { shirt: shirt('#1a1a1e', '#1a1a1e', { weave: 'vinyl' }), pants: pants('#1a1a1e', { weave: 'vinyl' }),
        hat: hat([{ t: 'box', p: [0, -0.2, 0.86], s: [1.3, 0.6, 0.2], c: '#3a8ac8', a: 0.6 },
                  { t: 'sph', p: [0, 0.1, 0], s: [1.7, 1.5, 1.7], c: '#1a1a1e' }]) }
    ],
    // Rooftops of Harrow Heights: December in the city -- overcoats and
    // scarves, the store's Santa and his elf, the construction crew, the
    // lounge's bartender and a party guest, the doorman
    rooftops: [
      CLASSIC,
      { shirt: shirt('#3a3a42', '#3a3a42', { weave: 'sp_tweed', stripe: '#a8282e' }), pants: pants('#2a2a30'),
        hair: hair([{ p: [0, 0.36, 0.06], s: [1.08, 0.44, 1.1], c: '#2a2014' }]) },
      { shirt: shirt('#c81a2a', '#c81a2a', { weave: 'xm_kfur', stripe: '#f2f2ee' }), pants: pants('#c81a2a'),
        hat: hat([{ t: 'cone', p: [0, 0.6, -0.1], s: [1.6, 1.6, 1.6], c: '#c81a2a' },
                  { t: 'cyl', p: [0, 0.0, 0], s: [1.8, 0.4, 1.8], c: '#f2f2ee' },
                  { t: 'sph', p: [0, 1.45, -0.2], s: [0.5, 0.5, 0.5], c: '#f2f2ee' },
                  { t: 'box', p: [0, -0.75, 0.86], s: [1.3, 0.9, 0.2], c: '#f2f2ee' }]) },
      { shirt: shirt('#2a8a3a', '#c81a2a', { stripes: 3, stripe: '#c81a2a' }), pants: pants('#c81a2a', { stripe: '#2a8a3a' }),
        hat: hat([{ t: 'cone', p: [0, 0.8, 0], s: [1.4, 2.0, 1.4], c: '#2a8a3a' },
                  { t: 'sph', p: [0, 1.9, 0], s: [0.4, 0.4, 0.4], c: '#f2d23a' }]) },
      { shirt: shirt('#e8c81a', '#2a3a5a', { stripe: '#c8cbcd', weave: 'hivis' }), pants: pants('#2a3a5a', { weave: 'denim' }),
        hat: hat([{ t: 'sph', p: [0, 0.2, 0], s: [1.7, 1.0, 1.7], c: '#e8c81a' }]) },
      { shirt: shirt('#f2f2f2', '#f2f2f2', { decal: 'tux' }), pants: pants('#1a1a1a'),
        hair: hair([{ p: [0, 0.38, 0.08], s: [1.08, 0.36, 1.1], c: '#1a1a1a' }]) },
      { shirt: shirt('#c8a83a', '#c8a83a', { weave: 'sequins', sleeves: 0.0 }), pants: pants('#c8a83a', { weave: 'sequins', length: 0.5 }),
        hair: hair([{ p: [0, 0.32, -0.08], s: [1.1, 0.5, 1.1], c: '#a8482a' },
                    { p: [0, -0.2, -0.56], s: [1.0, 1.2, 0.3], c: '#a8482a' }]) },
      { shirt: shirt('#2a2a5a', '#2a2a5a', { weave: 'xm_livery' }), pants: pants('#2a2a5a', { stripe: '#d8b84a' }),
        hat: hat([{ t: 'cyl', p: [0, 0.24, 0], s: [1.7, 0.5, 1.7], c: '#2a2a5a' },
                  { t: 'box', p: [0, 0.06, 0.92], s: [1.3, 0.1, 0.5], c: '#1a1a1a' },
                  { t: 'cyl', p: [0, 0.48, 0], s: [1.72, 0.08, 1.72], c: '#d8b84a' }]) }
    ],
    // Glasshouse Gardens: the gardeners, a botanist, visitors in their
    // macs, a wedding party (the bride, the groom), the guide in her helmet
    gardens: [
      CLASSIC,
      { shirt: shirt('#3a6a3a', '#e8e0cc', { weave: 'canvas' }), pants: pants('#5a4a3a'),
        hat: hat([{ t: 'cyl', p: [0, 0.12, 0], s: [2.6, 0.12, 2.6], c: '#d8c088' },
                  { t: 'cyl', p: [0, 0.4, 0], s: [1.4, 0.5, 1.4], c: '#d8c088' }]) },
      { shirt: shirt('#f2f2ee', '#f2f2ee', { weave: 'canvas', decal: 'logo_block' }), pants: pants('#3a3a42'),
        hat: hat([{ t: 'box', p: [0.42, -0.1, 0.84], s: [0.6, 0.4, 0.08], c: '#2a2a2a', a: 0.7 },
                  { t: 'box', p: [-0.42, -0.1, 0.84], s: [0.6, 0.4, 0.08], c: '#2a2a2a', a: 0.7 }]),
        hair: hair([{ p: [0, 0.36, -0.04], s: [1.1, 0.44, 1.1], c: '#8a8a88' }]) },
      { shirt: shirt('#e8c81a', '#e8c81a', { hood: true, weave: 'vinyl' }), pants: pants('#3a4a6a', { weave: 'denim' }) },
      { shirt: shirt('#f6f2ea', '#f6f2ea', { weave: 'lace' }), pants: pants('#f6f2ea', { weave: 'lace' }),
        hat: hat([{ t: 'box', p: [0, -0.4, -0.5], s: [1.9, 2.6, 0.2], c: '#f6f2ea', a: 0.45 },
                  { t: 'cyl', p: [0, 0.3, 0], s: [1.2, 0.2, 1.2], c: '#e8d8b0' }]),
        hair: hair([{ p: [0, 0.34, -0.06], s: [1.08, 0.46, 1.06], c: '#6a4a2a' }]) },
      { shirt: shirt('#1a1a1e', '#1a1a1e', { decal: 'tux' }), pants: pants('#1a1a1e'),
        hair: hair([{ p: [0, 0.38, 0.08], s: [1.08, 0.38, 1.1], c: '#2a1a0a' }]) },
      { shirt: shirt('#2a3a4a', '#2a3a4a', { decal: 'logo_block' }), pants: pants('#2a3a4a'),
        hat: hat([{ t: 'box', p: [0, 0.14, 0], s: [1.66, 0.28, 1.66], c: '#1a2a3a' },
                  { t: 'box', p: [0, 0.06, 0.95], s: [1.3, 0.1, 0.5], c: '#1a1a1a' }]) },
      { shirt: shirt('#c8b888', '#c8b888', { sleeves: 0.4 }), pants: pants('#8a7a5a', { length: 0.55 }),
        hat: hat([{ t: 'sph', p: [0, 0.3, 0], s: [1.9, 1.2, 1.9], c: '#e8e0c8' },
                  { t: 'cyl', p: [0, 0.04, 0], s: [2.2, 0.12, 2.2], c: '#e8e0c8' }]) }
    ],
    fireworks: [
      CLASSIC,
      // the shooter: fire-resistant navy coveralls, the hard hat and its face shield
      { shirt: shirt('#2a3a5a', '#2a3a5a', { weave: 'canvas', decal: 'chevron' }), pants: pants('#2a3a5a', { weave: 'canvas' }),
        hat: hat([{ t: 'sph', p: [0, 0.3, 0], s: [1.9, 1.2, 1.9], c: '#e8c83a' },
                  { t: 'cyl', p: [0, 0.04, 0], s: [2.2, 0.12, 2.2], c: '#e8c83a' },
                  { t: 'box', p: [0, -0.32, 0.98], s: [1.6, 1.0, 0.06], c: '#b8d8e8', a: 0.4 }]) },
      // off the shell line: a cotton smock and a paper cap
      { shirt: shirt('#d8ccb0', '#d8ccb0', { weave: 'linen' }), pants: pants('#6a6a66'),
        hat: hat([{ t: 'cyl', p: [0, 0.18, 0], s: [1.7, 0.36, 1.7], c: '#f2f2ee' }]) },
      // the outlet's clerk: the red polo and the visor
      { shirt: shirt('#c8282a', '#c8282a', { sleeves: 0.4, decal: 'logo_block' }), pants: pants('#c8b088'),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [1.72, 0.22, 1.72], c: '#c8282a' },
                  { t: 'box', p: [0, 0.04, 0.98], s: [1.4, 0.08, 0.7], c: '#c8282a' }]) },
      // come for the show: the picnic gingham and the striped foam topper
      { shirt: shirt('#c83a3a', '#c83a3a', { weave: 'jl_gingham' }), pants: pants('#3a4a7a', { weave: 'denim', length: 0.55 }),
        hat: hat([{ t: 'cyl', p: [0, 0.06, 0], s: [2.2, 0.12, 2.2], c: '#2a3a8a' },
                  { t: 'cyl', p: [0, 0.32, 0], s: [1.46, 0.4, 1.46], c: '#2a3a8a' },
                  { t: 'cyl', p: [0, 0.86, 0], s: [1.4, 0.7, 1.4], c: '#f2f2ee' },
                  { t: 'cyl', p: [0, 1.5, 0], s: [1.4, 0.6, 1.4], c: '#c8282a' }]) },
      // the works fire brigade: the turnout coat and the red helmet
      { shirt: shirt('#c8a868', '#c8a868', { weave: 'hivis' }), pants: pants('#3a3a3a'),
        hat: hat([{ t: 'sph', p: [0, 0.32, 0], s: [1.8, 1.1, 1.9], c: '#c42b20' },
                  { t: 'cyl', p: [0, 0.06, -0.12], s: [2.4, 0.1, 2.6], c: '#c42b20' },
                  { t: 'box', p: [0, 0.52, 0.92], s: [0.6, 0.6, 0.08], c: '#e8c83a' }]) },
      // the night watchman
      { shirt: shirt('#2a3442', '#2a3442', { decal: 'logo_block' }), pants: pants('#2a3442'),
        hat: hat([{ t: 'box', p: [0, 0.14, 0], s: [1.66, 0.28, 1.66], c: '#1a2230' },
                  { t: 'box', p: [0, 0.06, 0.95], s: [1.3, 0.1, 0.5], c: '#1a1a1a' }]) },
      // Miss Firecracker: the sequins, the sash, the tiara
      { shirt: shirt('#c82a3a', '#c82a3a', { weave: 'sequins', sleeves: 0.0 }), pants: pants('#c82a3a', { weave: 'sequins' }),
        hat: hat([{ t: 'box', p: [0, 0.22, 0.56], s: [1.0, 0.24, 0.08], c: '#e8c83a' },
                  { t: 'box', p: [0, 0.4, 0.56], s: [0.24, 0.24, 0.08], c: '#e8c83a', r: [0, 0, 0.785] }]),
        hair: hair([{ p: [0, 0.34, -0.1], s: [1.1, 0.5, 1.1], c: '#e8b84a' },
                    { p: [0, -0.4, -0.5], s: [1.1, 1.2, 0.3], c: '#e8b84a' }]) }
    ],
    mount: [
      CLASSIC,
      // a brother of the abbey: the brown habit, the cowl up, the rope belt
      { shirt: shirt('#5a4028', '#5a4028', { hood: true, weave: 'canvas' }), pants: pants('#5a4028', { weave: 'canvas' }),
        hat: hat([{ t: 'box', p: [0, -1.25, 0], s: [1.9, 0.18, 1.3], c: '#c8b088' }]) },
      // a sister: black and white
      { shirt: shirt('#1a1a1e', '#1a1a1e'), pants: pants('#1a1a1e'),
        hat: hat([{ t: 'box', p: [0, 0.1, -0.1], s: [1.9, 1.0, 1.9], c: '#1a1a1e' },
                  { t: 'box', p: [0, -0.2, 0.9], s: [1.5, 0.3, 0.1], c: '#f2f2ee' },
                  { t: 'box', p: [0, -0.9, -0.6], s: [1.9, 1.6, 0.3], c: '#1a1a1e' }]) },
      // a pilgrim: the cloak, the scallop shell on the hat brim
      { shirt: shirt('#6a5a48', '#6a5a48', { weave: 'linen' }), pants: pants('#4a4038'),
        hat: hat([{ t: 'cyl', p: [0, 0.08, 0], s: [2.6, 0.12, 2.6], c: '#3a3028' },
                  { t: 'cyl', p: [0, 0.34, 0], s: [1.4, 0.4, 1.4], c: '#3a3028' },
                  { t: 'box', p: [0, 0.16, 1.24], s: [0.5, 0.44, 0.08], c: '#f2e8d8' }]) },
      // caught by the tide on the causeway: the yellow cagoule
      { shirt: shirt('#e8c81a', '#e8c81a', { hood: true, weave: 'vinyl' }), pants: pants('#3a4a6a', { weave: 'denim' }) },
      // Mother Bride's cook: whites and the toque
      { shirt: shirt('#f2f2ee', '#f2f2ee', { weave: 'canvas' }), pants: pants('#3a3a3a', { weave: 'jl_gingham' }),
        hat: hat([{ t: 'cyl', p: [0, 0.6, 0], s: [1.5, 1.2, 1.5], c: '#f6f6f2' },
                  { t: 'sph', p: [0, 1.2, 0], s: [1.8, 0.7, 1.8], c: '#f6f6f2' }]) },
      // the cockle picker off the flats: oilskins and the sou'wester
      { shirt: shirt('#e8a81a', '#e8a81a', { weave: 'vinyl' }), pants: pants('#e8a81a', { weave: 'vinyl' }),
        hat: hat([{ t: 'sph', p: [0, 0.24, 0], s: [1.8, 0.9, 1.8], c: '#e8a81a' },
                  { t: 'cyl', p: [0, 0.02, -0.25], s: [2.2, 0.1, 2.5], c: '#e8a81a' }]) },
      // the shepherd off the salt meadow: the fisherman's knit and the flat cap
      { shirt: shirt('#2a3a5a', '#2a3a5a', { weave: 'knit' }), pants: pants('#5a4a38', { weave: 'sp_tweed' }),
        hat: hat([{ t: 'box', p: [0, 0.12, 0.1], s: [1.7, 0.24, 1.8], c: '#6a5a44' },
                  { t: 'box', p: [0, 0.04, 0.98], s: [1.4, 0.08, 0.5], c: '#6a5a44' }]) }
    ],
    waterpark: [
      CLASSIC,
      // the lifeguard: the red shorts, the white vest, the shades
      { shirt: shirt('#f2f2ee', '#f2f2ee', { sleeves: 0.0 }), pants: pants('#c82a2a', { length: 0.35 }),
        hat: hat([{ t: 'box', p: [0.42, -0.1, 0.84], s: [0.6, 0.36, 0.08], c: '#1a1a1a' },
                  { t: 'box', p: [-0.42, -0.1, 0.84], s: [0.6, 0.36, 0.08], c: '#1a1a1a' }]) },
      // trunks, a rash vest and the goggles pushed up
      { shirt: shirt('#2ac8c8', '#2ac8c8', { sleeves: 0.3, weave: 'vinyl' }), pants: pants('#ff7a5a', { length: 0.35 }),
        hat: hat([{ t: 'box', p: [0, 0.3, 0.86], s: [1.4, 0.3, 0.1], c: '#2a2a2a' },
                  { t: 'box', p: [0.36, 0.3, 0.9], s: [0.5, 0.36, 0.12], c: '#6ad8ff', a: 0.7 },
                  { t: 'box', p: [-0.36, 0.3, 0.9], s: [0.5, 0.36, 0.12], c: '#6ad8ff', a: 0.7 }]) },
      // a day out: the loud shirt and the bucket hat
      { shirt: shirt('#ff8a3a', '#ff8a3a', { sleeves: 0.4, decal: 'flowers' }), pants: pants('#c8b088', { length: 0.55 }),
        hat: hat([{ t: 'cyl', p: [0, 0.2, 0], s: [1.8, 0.4, 1.8], c: '#e8e0c8' },
                  { t: 'cyl', p: [0, 0.02, 0], s: [2.3, 0.08, 2.3], c: '#e8e0c8' }]) },
      // King Splash himself, the costume anyway: green, the frog head, the crown
      { shirt: shirt('#4aa83a', '#4aa83a', { weave: 'fur' }), pants: pants('#4aa83a', { weave: 'fur' }),
        hat: hat([{ t: 'sph', p: [0, 0.2, 0.1], s: [2.2, 1.8, 2.2], c: '#4aa83a' },
                  { t: 'sph', p: [0.5, 0.9, 0.7], s: [0.7, 0.7, 0.7], c: '#f2f2ee' },
                  { t: 'sph', p: [-0.5, 0.9, 0.7], s: [0.7, 0.7, 0.7], c: '#f2f2ee' },
                  { t: 'cyl', p: [0, 1.25, 0], s: [1.2, 0.5, 1.2], c: '#e8c35a' }]) },
      // a hotel guest in the robe, a towel round the head
      { shirt: shirt('#f6f6f2', '#f6f6f2', { weave: 'knit' }), pants: pants('#f6f6f2', { weave: 'knit' }),
        hat: hat([{ t: 'sph', p: [0, 0.4, -0.05], s: [1.8, 1.0, 1.8], c: '#f2f2ee' }]) },
      // Kraken Bites: the yellow shirt, the paper hat
      { shirt: shirt('#ffd84a', '#ffd84a', { decal: 'logo_block' }), pants: pants('#c82a2a'),
        hat: hat([{ t: 'box', p: [0, 0.3, 0], s: [0.6, 0.6, 1.8], c: '#f6f6f2' }]) },
      // up out of the dive pool: the wetsuit, the mask and snorkel
      { shirt: shirt('#1a1a1e', '#1a1a1e', { weave: 'vinyl' }), pants: pants('#1a1a1e', { weave: 'vinyl' }),
        hat: hat([{ t: 'box', p: [0, -0.15, 0.86], s: [1.3, 0.6, 0.14], c: '#8ad8ff', a: 0.6 },
                  { t: 'cyl', p: [0.75, 0.0, 0.5], s: [0.18, 1.4, 0.18], c: '#ffd84a' }]) }
    ],
    caverns: [
      CLASSIC,
      // the caver: the muddy orange oversuit, the helmet and its headlamp
      { shirt: shirt('#d86a2a', '#d86a2a', { weave: 'canvas' }), pants: pants('#a8582a', { weave: 'canvas' }),
        hat: hat([{ t: 'sph', p: [0, 0.32, 0], s: [1.86, 1.2, 1.9], c: '#f2f2ee' },
                  { t: 'cyl', p: [0, 0.04, 0], s: [2.0, 0.1, 2.06], c: '#f2f2ee' },
                  { t: 'box', p: [0, 0.38, 0.94], s: [0.5, 0.4, 0.2], c: '#2a2a2e', m: 'metal' },
                  { t: 'cyl', p: [0, 0.38, 1.05], s: [0.34, 0.06, 0.34], c: '#fff2c8', m: 'neon', r: [1.5708, 0, 0] }]) },
      // the tour guide: the khaki shirt with the cave on the pocket, the ranger hat
      { shirt: shirt('#b8a878', '#b8a878', { sleeves: 0.4, decal: 'logo_block' }), pants: pants('#5a5a3a', { length: 0.55 }),
        hat: hat([{ t: 'cyl', p: [0, 0.06, 0], s: [2.6, 0.1, 2.6], c: '#8a6a3a' },
                  { t: 'cyl', p: [0, 0.38, 0], s: [1.5, 0.6, 1.5], c: '#8a6a3a' },
                  { t: 'cyl', p: [0, 0.18, 0], s: [1.54, 0.12, 1.54], c: '#3a2a1a' }]) },
      // out of the old workings: the hickory shirt, the soft cap and its candle
      { shirt: shirt('#3a4a5a', '#3a4a5a', { weave: 'xm_hickory' }), pants: pants('#4a4038', { weave: 'canvas' }),
        hat: hat([{ t: 'cyl', p: [0, 0.18, 0], s: [1.8, 0.36, 1.8], c: '#3a3028' },
                  { t: 'cyl', p: [0, 0.02, 0.1], s: [2.0, 0.08, 2.2], c: '#3a3028' },
                  { t: 'cyl', p: [0, 0.4, 0.92], s: [0.2, 0.5, 0.2], c: '#f2e8c8' },
                  { t: 'sph', p: [0, 0.74, 0.92], s: [0.18, 0.3, 0.18], c: '#ffb84a', m: 'neon' }]),
        hair: hair([{ p: [0, -0.62, 0.62], s: [1.2, 0.6, 0.4], c: '#5a4a3a' }]) },
      // on the tour in the rain poncho they hand out at the top
      { shirt: shirt('#8ac8e8', '#8ac8e8', { hood: true, weave: 'vinyl' }), pants: pants('#c8b088', { length: 0.55 }) },
      // the geologist: the field vest, the boonie hat, the hand lens on its cord
      { shirt: shirt('#7a6a4a', '#d8d0c0', { weave: 'canvas', decal: 'chevron' }), pants: pants('#5a5048', { weave: 'denim' }),
        hat: hat([{ t: 'cyl', p: [0, 0.22, 0], s: [1.76, 0.44, 1.76], c: '#8a7a5a' },
                  { t: 'cyl', p: [0, 0.04, 0], s: [2.4, 0.08, 2.4], c: '#8a7a5a' },
                  { t: 'box', p: [0.3, -0.1, 0.9], s: [0.34, 0.34, 0.08], c: '#c8e8f2', a: 0.7 }]) },
      // the cave diver: the drysuit, the hood, the mask and the twin lamps
      { shirt: shirt('#1a2a4a', '#e8c81a', { hood: true, weave: 'vinyl' }), pants: pants('#1a2a4a', { weave: 'vinyl' }),
        hat: hat([{ t: 'box', p: [0, -0.15, 0.86], s: [1.3, 0.6, 0.14], c: '#8ad8ff', a: 0.6 },
                  { t: 'cyl', p: [0.66, 0.3, 0.6], s: [0.3, 0.6, 0.3], c: '#2a2a2e', m: 'metal', r: [1.5708, 0, 0] },
                  { t: 'cyl', p: [-0.66, 0.3, 0.6], s: [0.3, 0.6, 0.3], c: '#2a2a2e', m: 'metal', r: [1.5708, 0, 0] },
                  { t: 'cyl', p: [0.66, 0.3, 0.92], s: [0.26, 0.04, 0.26], c: '#f2f8ff', m: 'neon', r: [1.5708, 0, 0] },
                  { t: 'cyl', p: [-0.66, 0.3, 0.92], s: [0.26, 0.04, 0.26], c: '#f2f8ff', m: 'neon', r: [1.5708, 0, 0] }]) },
      // the gift kiosk: the souvenir fleece and the lanyard, the glow stick still lit
      { shirt: shirt('#2a6a5a', '#2a6a5a', { weave: 'knit', decal: 'logo_block' }), pants: pants('#2a2a2e'),
        hat: hat([{ t: 'box', p: [0, -1.5, 0.9], s: [0.1, 0.9, 0.1], c: '#c82a3a' },
                  { t: 'box', p: [0.3, -0.8, 0.92], s: [0.08, 0.7, 0.08], c: '#6af2c8', m: 'neon', r: [0, 0, 0.5] }]) }
    ],
    riverboat: [
      CLASSIC,
      // the dealer off the casino floor: the tux front, the green eyeshade
      { shirt: shirt('#f4f4f0', '#f4f4f0', { decal: 'tux' }), pants: pants('#1a1a1e'),
        hat: hat([{ t: 'box', p: [0, 0.14, 0.62], s: [1.7, 0.1, 0.9], c: '#2a9a5a', a: 0.75 },
                  { t: 'box', p: [0, 0.22, 0.0], s: [1.66, 0.22, 1.66], c: '#1a3a2a' }]) },
      // the riverboat gambler: the black frock coat, the flat-brimmed hat
      { shirt: shirt('#1e1e24', '#1e1e24', { weave: 'pinstripe' }), pants: pants('#2a2a30', { weave: 'pinstripe' }),
        hat: hat([{ t: 'cyl', p: [0, 0.08, 0], s: [2.6, 0.1, 2.6], c: '#1a1a1e' },
                  { t: 'cyl', p: [0, 0.42, 0], s: [1.5, 0.7, 1.5], c: '#1a1a1e' },
                  { t: 'cyl', p: [0, 0.18, 0], s: [1.54, 0.14, 1.54], c: '#8a2a24' }]) },
      // a belle from the ball upstairs: the pastel gown, the sun hat and its ribbon
      { shirt: shirt('#f2c8d8', '#f2c8d8', { sleeves: 0.3, weave: 'lace' }), pants: pants('#f2c8d8', { weave: 'lace' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [3.0, 0.08, 3.0], c: '#f2e8c8' },
                  { t: 'cyl', p: [0, 0.34, 0], s: [1.6, 0.5, 1.6], c: '#f2e8c8' },
                  { t: 'cyl', p: [0, 0.22, 0], s: [1.64, 0.18, 1.64], c: '#8ab8e8' }]),
        hair: hair([{ p: [0, 0.3, -0.1], s: [1.2, 0.6, 1.2], c: '#8a5a2a' },
                    { p: [0, -0.6, -0.5], s: [1.2, 1.4, 0.4], c: '#8a5a2a' }]) },
      // the deckhand: the striped jersey, the dungarees, the watch cap
      { shirt: shirt('#f2f2ee', '#f2f2ee', { stripes: 5, stripe: '#2a3a6a' }), pants: pants('#3a4a6a', { weave: 'denim' }),
        hat: hat([{ t: 'cyl', p: [0, 0.24, 0], s: [1.7, 0.5, 1.7], c: '#b8282a' },
                  { t: 'cyl', p: [0, 0.02, 0], s: [1.78, 0.18, 1.78], c: '#a8222a' }]) },
      // the captain himself: the white tunic with the brass, the cap with the peak
      { shirt: shirt('#f6f4ee', '#f6f4ee', { decal: 'chevron' }), pants: pants('#f6f4ee', { cuff: '#c8b088' }),
        hat: hat([{ t: 'cyl', p: [0, 0.24, 0], s: [1.84, 0.44, 1.84], c: '#f6f4ee' },
                  { t: 'cyl', p: [0, 0.04, 0], s: [1.66, 0.12, 1.66], c: '#1a1a1e' },
                  { t: 'box', p: [0, 0.02, 0.9], s: [1.3, 0.1, 0.6], c: '#1a1a1e' },
                  { t: 'box', p: [0, 0.26, 0.92], s: [0.4, 0.3, 0.06], c: '#e2b04a', m: 'metal' }]) },
      // a hand off the gin: the flannel, the bib overalls, the straw hat
      { shirt: shirt('#a83a2a', '#a83a2a', { weave: 'flannel', sleeves: 0.5 }), pants: pants('#3a5a8a', { weave: 'denim' }),
        hat: hat([{ t: 'cyl', p: [0, 0.08, 0], s: [2.5, 0.1, 2.5], c: '#d8b870' },
                  { t: 'cyl', p: [0, 0.4, 0], s: [1.4, 0.6, 1.4], c: '#d8b870' }]) },
      // the showboat quartet: the candy-striped blazer and the straw boater
      { shirt: shirt('#c42b20', '#c42b20', { stripes: 4, stripe: '#f2f2ee' }), pants: pants('#f2f2ee'),
        hat: hat([{ t: 'cyl', p: [0, 0.06, 0], s: [2.3, 0.08, 2.3], c: '#e8d08a' },
                  { t: 'cyl', p: [0, 0.34, 0], s: [1.6, 0.52, 1.6], c: '#e8d08a' },
                  { t: 'cyl', p: [0, 0.3, 0], s: [1.64, 0.2, 1.64], c: '#1a2a5a' }]) },
      // the cotton broker in his seersucker, the bow tie askew
      { shirt: shirt('#b8c8dc', '#b8c8dc', { weave: 'pinstripe' }), pants: pants('#b8c8dc', { weave: 'pinstripe' }),
        hat: hat([{ t: 'box', p: [0, -0.95, 0.92], s: [0.7, 0.3, 0.12], c: '#8a2a5a', r: [0, 0, 0.3] }]) }
    ],
    renfaire: [
      CLASSIC,
      // a knight of the lists: plate and rivets, the red chevron on his
      // surcoat, an open bascinet with its nasal bar and a plume
      { shirt: shirt('#c42b2a', '#9a9ea8', { decal: 'chevron' }), pants: pants('#8a8e96', { weave: 'rivets' }),
        hat: hat([{ t: 'box', p: [0, 0.12, 0], s: [1.76, 0.34, 1.76], c: '#a8acb4', m: 'metal' },
                  { t: 'box', p: [-0.86, -0.55, 0], s: [0.1, 1.3, 1.76], c: '#a8acb4', m: 'metal' },
                  { t: 'box', p: [0.86, -0.55, 0], s: [0.1, 1.3, 1.76], c: '#a8acb4', m: 'metal' },
                  { t: 'box', p: [0, -0.55, -0.86], s: [1.76, 1.3, 0.1], c: '#a8acb4', m: 'metal' },
                  { t: 'box', p: [0, -0.42, 0.9], s: [0.16, 0.9, 0.08], c: '#8a8e96', m: 'metal' },
                  { t: 'box', p: [0, 0.75, -0.3], s: [0.3, 1.0, 1.3], c: '#c42b2a' }]) },
      // the fool: harlequin diamonds, the cap of three points with its bells
      { shirt: shirt('#7a3aa8', '#7a3aa8', { weave: 'harlequin' }), pants: pants('#e8b83a', { weave: 'sp26_motley' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [1.76, 0.3, 1.76], c: '#7a3aa8' },
                  { t: 'cone', p: [-0.6, 0.62, 0], s: [0.6, 1.2, 0.6], c: '#c42b2a', r: [0, 0, 0.7] },
                  { t: 'cone', p: [0.6, 0.62, 0], s: [0.6, 1.2, 0.6], c: '#2a8a4a', r: [0, 0, -0.7] },
                  { t: 'cone', p: [0, 0.72, -0.5], s: [0.6, 1.2, 0.6], c: '#e8b83a', r: [-0.7, 0, 0] },
                  { t: 'sph', p: [-1.05, 0.95, 0], s: [0.3, 0.3, 0.3], c: '#f2d24a', m: 'metal' },
                  { t: 'sph', p: [1.05, 0.95, 0], s: [0.3, 0.3, 0.3], c: '#f2d24a', m: 'metal' },
                  { t: 'sph', p: [0, 1.08, -1.0], s: [0.3, 0.3, 0.3], c: '#f2d24a', m: 'metal' }]) },
      // a lady of the court: the velvet gown and the steeple hennin with
      // its veil trailing behind
      { shirt: shirt('#2a6a4a', '#2a6a4a', { weave: 'lace', sleeves: 1.0 }), pants: pants('#2a6a4a', { weave: 'lace' }),
        hat: hat([{ t: 'cyl', p: [0, 0.1, 0], s: [1.7, 0.3, 1.7], c: '#e8b83a' },
                  { t: 'cone', p: [0, 1.25, -0.35], s: [1.2, 2.6, 1.2], c: '#e8b8d8', r: [-0.35, 0, 0] },
                  { t: 'box', p: [0, 0.6, -1.25], s: [0.9, 2.4, 0.06], c: '#f6f2f8', a: 0.7, r: [0.35, 0, 0] }]),
        hair: hair([{ p: [0, -0.7, -0.62], s: [1.4, 1.2, 0.4], c: '#c8a050' }]) },
      // the friar: the brown habit, the rope at his middle, the tonsure
      { shirt: shirt('#6a4a2e', '#6a4a2e', { weave: 'canvas', sleeves: 1.0 }), pants: pants('#6a4a2e', { weave: 'canvas' }),
        hair: hair([{ p: [0, -0.28, 0.82], s: [1.7, 0.36, 0.1], c: '#5a3a22' },
                    { p: [0, -0.28, -0.82], s: [1.7, 0.36, 0.1], c: '#5a3a22' },
                    { p: [-0.82, -0.28, 0], s: [0.1, 0.36, 1.7], c: '#5a3a22' },
                    { p: [0.82, -0.28, 0], s: [0.1, 0.36, 1.7], c: '#5a3a22' }]),
        hat: hat([{ t: 'box', p: [0, -2.6, 0], s: [2.1, 0.2, 1.1], c: '#d8c08a' }]) },
      // the alewife from the mead tent: the laced bodice, the long red
      // skirt, the linen cap
      { shirt: shirt('#f2ead8', '#f2ead8', { weave: 'linen', sleeves: 0.5 }), pants: pants('#8a2a2a', { weave: 'canvas' }),
        hat: hat([{ t: 'sph', p: [0, 0.12, -0.1], s: [1.74, 0.8, 1.74], c: '#f6f2e6' },
                  { t: 'box', p: [0, -1.9, 0.62], s: [0.9, 1.0, 0.06], c: '#3a2a1a' }]),
        hair: hair([{ p: [0, -0.5, -0.66], s: [1.3, 1.0, 0.3], c: '#a84a1a' }]) },
      // the herald: the tabard in blue and gold, the velvet cap and feather
      { shirt: shirt('#2a5ab8', '#e8b83a', { stripes: 2, stripe: '#e8b83a' }), pants: pants('#e8b83a'),
        hat: hat([{ t: 'cyl', p: [0, 0.16, 0], s: [1.9, 0.36, 1.9], c: '#2a2a6a' },
                  { t: 'box', p: [0.5, 0.65, -0.2], s: [0.12, 1.2, 0.4], c: '#f4f2ea', r: [0, 0, -0.5] }]) },
      // the day tripper: the souvenir crown, the faire T-shirt, the shorts
      { shirt: shirt('#3a8ad8', '#3a8ad8', { decal: 'logo_block', sleeves: 0.3 }), pants: pants('#c8b088', { length: 0.5 }),
        hat: hat([{ t: 'cyl', p: [0, 0.22, 0], s: [1.8, 0.44, 1.8], c: '#e8c83a', m: 'metal' },
                  { t: 'cone', p: [0.66, 0.6, 0], s: [0.36, 0.5, 0.36], c: '#e8c83a', m: 'metal' },
                  { t: 'cone', p: [-0.66, 0.6, 0], s: [0.36, 0.5, 0.36], c: '#e8c83a', m: 'metal' },
                  { t: 'cone', p: [0, 0.6, 0.66], s: [0.36, 0.5, 0.36], c: '#e8c83a', m: 'metal' },
                  { t: 'cone', p: [0, 0.6, -0.66], s: [0.36, 0.5, 0.36], c: '#e8c83a', m: 'metal' },
                  { t: 'sph', p: [0, 0.24, 0.9], s: [0.3, 0.3, 0.1], c: '#c42b2a' }]) },
      // an archer out of the greenwood: Lincoln green, the feathered cap
      { shirt: shirt('#3a6a2a', '#3a6a2a', { weave: 'linen', sleeves: 1.0 }), pants: pants('#5a4a2a'),
        hat: hat([{ t: 'cone', p: [0, 0.3, -0.15], s: [1.9, 0.8, 2.1], c: '#2a5a22', r: [-0.15, 0, 0] },
                  { t: 'box', p: [0.6, 0.65, -0.45], s: [0.1, 0.24, 1.6], c: '#c42b2a', r: [0.5, 0, 0] }]) }
    ],
    tvstation: [
      CLASSIC,
      // the anchor: the navy suit, the red tie, the hair that does not move
      { shirt: shirt('#1e2a4a', '#1e2a4a', { decal: 'tux' }), pants: pants('#1e2a4a'),
        hair: hair([{ p: [0, 0.22, 0.05], s: [1.8, 0.5, 1.8], c: '#5a3a22' },
                    { p: [0.3, 0.34, 0.55], s: [1.0, 0.4, 0.8], c: '#5a3a22' }]) },
      // the weatherman: the loud check jacket, the bow tie, the pointer
      { shirt: shirt('#c8742a', '#c8742a', { weave: 'flannel' }), pants: pants('#5a4a3a'),
        hat: hat([{ t: 'box', p: [0, -0.95, 0.92], s: [0.8, 0.3, 0.12], c: '#2a5ac8' }]) },
      // a cameraman: the black tee, the cargo pants, the headset
      { shirt: shirt('#1e1e22', '#1e1e22', { sleeves: 0.4 }), pants: pants('#5a5a3e', { weave: 'canvas' }),
        hat: hat([{ t: 'box', p: [0, 0.12, 0], s: [1.9, 0.2, 0.3], c: '#2a2a2e' },
                  { t: 'box', p: [-0.92, -0.55, 0], s: [0.24, 0.8, 0.7], c: '#2a2a2e' },
                  { t: 'box', p: [0.92, -0.55, 0], s: [0.24, 0.8, 0.7], c: '#2a2a2e' },
                  { t: 'box', p: [-0.7, -0.9, 0.6], s: [0.08, 0.08, 0.7], c: '#2a2a2e', r: [0, 0.5, 0] }]) },
      // Captain Cosmo himself: the silver suit, the bubble helmet, the antenna
      { shirt: shirt('#e8e8ee', '#e8e8ee', { decal: 'chevron' }), pants: pants('#e8e8ee', { weave: 'rivets' }),
        hat: hat([{ t: 'sph', p: [0, -0.5, 0], s: [2.5, 2.5, 2.5], c: '#cfe6ff', a: 0.4 },
                  { t: 'cyl', p: [0, 0.9, 0], s: [0.12, 1.0, 0.12], c: '#8a8a8a' },
                  { t: 'sph', p: [0, 1.45, 0], s: [0.4, 0.4, 0.4], c: '#ff3a3a' }]) },
      // the transmitter engineer: hi-vis over coveralls, the hard hat
      { shirt: shirt('#e8d02a', '#3a4a6a', { weave: 'hivis' }), pants: pants('#3a4a6a', { weave: 'denim' }),
        hat: hat([{ t: 'sph', p: [0, 0.25, 0], s: [1.86, 1.0, 1.86], c: '#f2f2ee' },
                  { t: 'cyl', p: [0, 0.05, 0.1], s: [2.1, 0.1, 2.3], c: '#f2f2ee' }]) },
      // the intern: the cardigan, the lanyard, the glasses
      { shirt: shirt('#8a6a9a', '#8a6a9a', { weave: 'knit' }), pants: pants('#3a3a44'),
        hat: hat([{ t: 'box', p: [0, -0.45, 0.9], s: [1.3, 0.3, 0.06], c: '#1a1a1a' },
                  { t: 'box', p: [0, -2.4, 0.62], s: [0.6, 0.8, 0.06], c: '#f2f2ee' }]) },
      // a waitress from the Six O'Clock Diner: pink, the apron, the paper cap
      { shirt: shirt('#f2a8c0', '#f2a8c0', { sleeves: 0.3 }), pants: pants('#f2a8c0', { length: 0.7 }),
        hat: hat([{ t: 'box', p: [0, 0.2, 0], s: [1.4, 0.4, 0.9], c: '#f2f2ee' },
                  { t: 'box', p: [0, -2.7, 0.62], s: [1.5, 1.6, 0.06], c: '#f2f2ee' }]),
        hair: hair([{ p: [0, -0.4, -0.66], s: [1.4, 1.2, 0.4], c: '#c8a050' }]) },
      // station security: the grey shirt with the patch, the peaked cap
      { shirt: shirt('#8a8e94', '#8a8e94', { decal: 'chevron' }), pants: pants('#2a2e36'),
        hat: hat([{ t: 'cyl', p: [0, 0.24, 0], s: [1.84, 0.44, 1.84], c: '#2a2e36' },
                  { t: 'box', p: [0, 0.02, 0.9], s: [1.3, 0.1, 0.6], c: '#1a1a1e' },
                  { t: 'box', p: [0, 0.26, 0.92], s: [0.4, 0.3, 0.06], c: '#c8c8cc', m: 'metal' }]) }
    ]
  };

  /* The specials: each one's silhouette says what it does. */
  var SPECIAL = {
    runner: { skin: '#7fb069', face: FACE_COMMON,
              shirt: shirt('#3a3a3a', '#3a3a3a', { sleeves: 0.0 }),
              pants: pants('#2a2a2a', { length: 0.5, stripe: '#e8e8e8' }) },
    bloater: { skin: '#a8b84a', face: zombieFace('#2a2a10', '#4a5a10'),
               shirt: shirt('#d8d0a0', '#a8b84a', { sleeves: 0.0 }), pants: pants('#4a4a3a') },
    bomber: { skin: '#6c9f68', face: FACE_RED,
              shirt: shirt('#5a4a34', '#5a4a34', { sleeves: 0.5 }), pants: pants('#3a3f46'),
              hat: hat([{ t: 'sph', p: [0, 0.3, 0], s: [1.62, 1.1, 1.62], c: '#3a3f46' },
                        { t: 'box', p: [0, 0.1, 0.9], s: [1.2, 0.1, 0.5], c: '#2a2f36' }]) },
    leaper: { skin: '#7a8a8a', face: FACE_RED,
              shirt: shirt('#3a3f4a', '#3a3f4a', { hood: true, weave: 'canvas' }),
              pants: pants('#2a2a30') },
    brute: { skin: '#4f7a3a', face: FACE_RED,
             shirt: shirt('#7a5230', '#4f7a3a', { sleeves: 0.0 }),
             pants: pants('#2f4f7a', { cuff: '#24384c' }) },
    spitter: { skin: '#9ad84a', face: FACE_GLOW,
               shirt: shirt('#4a6a2a', '#9ad84a', { sleeves: 0.2 }), pants: pants('#3a4a2a'),
               hair: hair([{ p: [0, 0.36, -0.1], s: [1.06, 0.4, 1.0], c: '#2a3a1a' }]) },
    screamer: { skin: '#c8d0c0', face: zombieFace('#141414', '#000000', [
                  { k: 'ellipse', x: 0.0, y: 0.2, w: 0.34, h: 0.42, c: '#000000' }]),
                shirt: shirt('#e8e8e2', '#e8e8e2', { sleeves: 0.6 }),
                pants: pants('#e8e8e2'),
                hair: hair([{ p: [0, 0.3, -0.06], s: [1.1, 0.5, 1.08], c: '#1a1a1a' },
                            { p: [0, -0.3, -0.42], s: [1.08, 1.3, 0.3], c: '#1a1a1a' }]) },
    riot: { skin: '#5f9a4c', face: FACE_COMMON,
            shirt: shirt('#1a1f2a', '#1a1f2a', { decal: 'chevron', stripe: '#3a4050' }),
            pants: pants('#1a1f2a', { cuff: '#0f1218' }),
            hat: hat([{ t: 'sph', p: [0, 0.32, 0], s: [1.7, 1.24, 1.72], c: '#1a1f2a', m: 'metal' },
                      { t: 'box', p: [0, -0.32, 0.84], s: [1.34, 0.9, 0.08], c: '#8ab0c8', a: 0.55 }]) },
    captain: { skin: '#7aa86a', face: zombieFace('#b6ff4a', '#1a3a08', [
                 { k: 'rect', x: -0.22, y: -0.14, w: 0.26, h: 0.2, c: '#111111' },
                 { k: 'rect', x: 0, y: -0.24, w: 0.9, h: 0.04, c: '#111111', rot: -0.3 }]),
               shirt: shirt('#7a1a1a', '#7a1a1a', { stripe: '#d8b84a', decal: 'tux' }),
               pants: pants('#2a2a2a', { cuff: '#4a3a1a' }),
               hat: hat([{ t: 'cyl', p: [0, 0.12, 0], s: [2.4, 0.14, 1.9], c: '#1a1a1a' },
                         { t: 'cyl', p: [0, 0.52, 0], s: [1.4, 0.8, 1.4], c: '#1a1a1a' },
                         { t: 'box', p: [0, 0.22, 0.92], s: [1.6, 0.36, 0.12], c: '#1a1a1a' },
                         { t: 'sph', p: [0, 0.56, 0.72], s: [0.4, 0.4, 0.1], c: '#e8e8e2' }]) },
    hive: { skin: '#9a8a4a', face: zombieFace('#1a0a04', '#3a1a04'),
            shirt: shirt('#5a4a2a', '#8a7a3a', { sleeves: 0.3 }), pants: pants('#4a3a2a') },
    ronin: { skin: '#6a9a5a', face: FACE_RED,
             shirt: shirt('#2a2a3a', '#2a2a3a', { stripe: '#8a1a1a' }),
             pants: pants('#1a1a24'),
             hat: hat([{ t: 'cone', p: [0, 0.42, 0], s: [2.8, 0.8, 2.8], c: '#c8a860' },
                       { t: 'cyl', p: [0, 0.06, 0], s: [1.5, 0.12, 1.5], c: '#8a7040' }]) },
    burrower: { skin: '#7a8a5a', face: FACE_COMMON,
                shirt: shirt('#3a5a7a', '#5a4a34', { sleeves: 0.6, weave: 'canvas' }),
                pants: pants('#3a5a7a'),
                hat: hat([{ t: 'sph', p: [0, 0.34, 0], s: [1.62, 1.18, 1.62], c: '#d8a01a' },
                          { t: 'box', p: [0, 0.12, 0.86], s: [1.35, 0.14, 0.7], c: '#d8a01a' },
                          { t: 'cyl', p: [0, 0.5, 0.82], s: [0.4, 0.4, 0.2], c: '#fff6c0',
                            m: 'neon', r: [1.5708, 0, 0] }]) },
    tank: { skin: '#5a7a4a', face: zombieFace('#c81e1e', '#2a0808'),
            shirt: shirt('#5a7a4a', '#5a7a4a', { sleeves: 0.0 }),
            pants: pants('#3a4a6a', { length: 0.7 }) }
  };

  /* A miner's pick: the handle runs out of the fist (z), and the head
     crosses it at the far end (y), each half sweeping back a little
     towards the hand, so the two points meet at the haft. */
  var PICKAXE = { data: { parts: [
    { t: 'cyl', p: [0, 0, 0.9], s: [0.18, 2.2, 0.18], c: '#6a4a2a', r: [1.5708, 0, 0] },
    { t: 'box', p: [0, 0.46, 1.9], s: [0.2, 0.95, 0.28], c: '#8a8f94', r: [-0.22, 0, 0], m: 'metal' },
    { t: 'box', p: [0, -0.46, 1.9], s: [0.2, 0.95, 0.28], c: '#8a8f94', r: [0.22, 0, 0], m: 'metal' },
    { t: 'box', p: [0, 0, 1.98], s: [0.26, 0.34, 0.34], c: '#5a5f64', m: 'metal' }] } };
  var KATANA = { data: { parts: [
    { t: 'box', p: [0, 0, 0.4], s: [0.16, 0.2, 0.8], c: '#1a1a1a' },
    { t: 'box', p: [0, 0, 2.1], s: [0.06, 0.18, 2.8], c: '#d8dde2', m: 'metal' }] } };
  var LANTERN = { data: { parts: [
    { t: 'cyl', p: [0, -0.4, 0.3], s: [0.6, 0.8, 0.6], c: '#9ad84a', m: 'neon' },
    { t: 'box', p: [0, 0.1, 0.3], s: [0.66, 0.12, 0.66], c: '#3a3a2a' }] } };

  /* The Mannequins' faces: no mouth to hang open, just a thin painted
     line; two dark hollows with a green pinprick deep in each; and one long
     crack from the crown down through an eye to the jaw, the green showing
     along it. */
  function mannequinFace(hollow, crack, lips, flip) {
    var f = flip ? -1 : 1;
    var path = [[0.09, -0.5], [0.15, -0.33], [0.2, -0.13], [0.28, 0.03], [0.24, 0.2], [0.29, 0.36]];
    var shapes = [
      { k: 'ellipse', x: -0.21, y: -0.12, w: 0.18, h: 0.14, c: hollow },
      { k: 'ellipse', x: 0.21, y: -0.12, w: 0.18, h: 0.14, c: hollow },
      { k: 'ellipse', x: -0.21, y: -0.11, w: 0.04, h: 0.04, c: '#c6ff5a' },
      { k: 'ellipse', x: 0.21, y: -0.11, w: 0.04, h: 0.04, c: '#c6ff5a' },
      { k: 'rect', x: 0, y: 0.25, w: 0.16, h: 0.018, c: lips }
    ];
    for (var i = 1; i < path.length; i++) {
      shapes.push({ k: 'line', x1: path[i - 1][0] * f, y1: path[i - 1][1], x2: path[i][0] * f,
                    y2: path[i][1], w: 0.024 - i * 0.002, c: crack });
    }
    // and a splinter off it across the brow
    shapes.push({ k: 'line', x1: 0.15 * f, y1: -0.33, x2: 0.03 * f, y2: -0.27, w: 0.014, c: crack });
    return shapes;
  }
  var FACE_PORCELAIN = mannequinFace('#3a342c', '#4f8a2a', '#9a6a62', false);
  var FACE_PORCELAIN_L = mannequinFace('#3a342c', '#4f8a2a', '#9a6a62', true);
  var FACE_GLOSS = mannequinFace('#060607', '#6fc23a', '#3a3a40', false);
  var FACE_BEIGE = mannequinFace('#3e3426', '#4f7a2a', '#8a5a4a', true);
  /* Eight of them, as the server's variants go: ``skin`` the shell,
     ``joint`` the balls at the shoulders, elbows, wrists, hips and knees,
     ``female`` the slighter build, ``extra`` what dressExtras adds (a dress,
     a tape measure, a sale sash) and ``armless`` the one that came off its
     stand without its left arm. */
  var MANNEQUINS = [
    { skin: '#ece4d4', joint: '#cfc4b0', face: FACE_PORCELAIN },
    { skin: '#f2efe8', joint: '#d6d1c6', face: FACE_PORCELAIN_L,
      shirt: shirt('#2a2d36', '#2a2d36', { decal: 'tux' }), pants: pants('#2a2d36') },
    { skin: '#2c2c31', joint: '#46464d', face: FACE_GLOSS },
    { skin: '#d9c4a0', joint: '#b8a27c', face: FACE_BEIGE, extra: 'tape' },
    { skin: '#ece4d4', joint: '#cfc4b0', face: FACE_PORCELAIN_L, female: true, extra: 'dress',
      shirt: shirt('#7a1626', '#7a1626', { sleeves: 0 }) },
    { skin: '#d4cfc6', joint: '#b5afa4', face: FACE_PORCELAIN,
      shirt: shirt('#6a7a6a', '#6a7a6a', { weave: 'knit' }), pants: pants('#34363c') },
    { skin: '#ece4d4', joint: '#cfc4b0', face: FACE_PORCELAIN, extra: 'sash' },
    { skin: '#e2cfb4', joint: '#c4ae8e', face: FACE_BEIGE, female: true, armless: true }
  ];

  function mannequinLook(variant) {
    return MANNEQUINS[((variant || 0) % MANNEQUINS.length + MANNEQUINS.length) % MANNEQUINS.length];
  }

  var descriptorCache = {};

  /* What a place's commons died in, from the place's own script: an array of
     looks, or a function handed the tailor's helpers (Zombies.dress) that
     returns one -- see the top of the file. */
  var DRESS = { shirt: shirt, pants: pants, hat: hat, hair: hair, CLASSIC: CLASSIC };
  function wardrobe(areaId, looks) {
    WARDROBE[areaId] = typeof looks === 'function' ? looks(DRESS) : looks;
    descriptorCache = {};
  }

  /* The rig descriptor for one infected: kind, area and variant. */
  function descriptorFor(kind, area, variant) {
    var key = kind + ':' + area + ':' + variant;
    if (descriptorCache[key]) return descriptorCache[key];
    var look, skin, face;
    if (kind === 'mannequin') {
      look = mannequinLook(variant);
      skin = look.skin;
      face = look.face;
    } else if (kind === 'common' || kind === 'mite') {
      var set = WARDROBE[area] || WARDROBE.town;
      look = set[variant % set.length];
      skin = SKINS[variant % SKINS.length];
      face = FACE_COMMON;
    } else {
      look = SPECIAL[kind] || CLASSIC;
      skin = look.skin || SKINS[0];
      face = look.face || FACE_COMMON;
    }
    var faceKey = 'zface_' + (face === FACE_COMMON ? 'common' : kind);
    if (kind === 'mannequin') faceKey += '_' + MANNEQUINS.indexOf(look);
    var female = kind === 'mannequin' ? !!look.female : variant % 3 === 1 && kind === 'common';
    var desc = {
      body_type: female ? 'female' : 'male',
      colors: { head: skin, torso: skin, left_arm: skin, right_arm: skin,
                left_leg: skin, right_leg: skin, hips: skin },
      items: {
        face: { item_id: faceKey, data: { shapes: face } },
        shirt: look.shirt || null, pants: look.pants || null,
        hat: look.hat || null, hair: look.hair || null
      }
    };
    descriptorCache[key] = desc;
    return desc;
  }

  // ------------------------------------------------------------ geometry
  function rotY(x, z, yaw) {
    var c = Math.cos(yaw), s = Math.sin(yaw);
    return [x * c + z * s, -x * s + z * c];
  }

  /* Scale a built rig about its feet: the avatar is authored at one size,
     a Tank is not. */
  function scaleParts(parts, origin, k) {
    if (k === 1) return parts;
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i];
      p.p = [origin[0] + (p.p[0] - origin[0]) * k, origin[1] + (p.p[1] - origin[1]) * k,
             origin[2] + (p.p[2] - origin[2]) * k];
      p.s = [p.s[0] * k, p.s[1] * k, p.s[2] * k];
    }
    return parts;
  }

  /* Tip a whole rig over about a point at its feet: forward for a body
     falling on its face, backward for a survivor down on their back.  Parts
     are turned about the body's own sideways axis, which composes with the
     renderer's yaw-then-pitch order exactly for every part facing the
     body's way (all of them, near enough). */
  function tiltParts(parts, pivot, yaw, angle) {
    if (!angle) return parts;
    var c = Math.cos(angle), s = Math.sin(angle);
    for (var i = 0; i < parts.length; i++) {
      var part = parts[i];
      var dx = part.p[0] - pivot[0], dy = part.p[1] - pivot[1], dz = part.p[2] - pivot[2];
      var local = rotY(dx, dz, -yaw);         // into the body's own frame
      var ly = dy * c - local[1] * s;
      var lz = dy * s + local[1] * c;
      var back = rotY(local[0], lz, yaw);
      part.p = [pivot[0] + back[0], pivot[1] + ly, pivot[2] + back[1]];
      var r = part.r || [0, yaw, 0];
      part.r = [r[0] + angle, r[1], r[2]];
    }
    return parts;
  }

  /* A part in the body's own frame: x across, y up, z forward. */
  function local(pos, yaw, x, y, z) {
    var xz = rotY(x, z, yaw);
    return [pos[0] + xz[0], pos[1] + y, pos[2] + xz[1]];
  }

  function rgb(hex) { return M.hexToRgb(hex); }

  /* The things that make a special what it is, built on to the rig in the
     body's own frame before it is scaled. */
  function dressExtras(parts, kind, origin, z, time, pose, fx) {
    var yaw = z.yaw;
    var lean = pose.lean || 0;
    function add(t, x, y, zz, s, c, extra) {
      var at = local(origin, yaw, x, y, zz + Math.sin(lean) * (y - 2.5) * 0.6);
      var part = { t: t, p: at, s: s, c: c, r: [lean * 0.6, yaw, 0] };
      if (extra) for (var k in extra) part[k] = extra[k];
      parts.push(part);
    }
    if (kind === 'bloater') {
      add('sph', 0, 2.9, 0.55, [3.4, 3.2, 3.0], '#b8c45a');
      add('sph', 0.9, 3.6, 1.6, [0.7, 0.7, 0.5], '#d8e07a');
      add('sph', -0.7, 2.4, 1.75, [0.6, 0.6, 0.4], '#d8e07a');
      add('sph', 0.3, 1.9, 1.6, [0.5, 0.5, 0.4], '#c8a03a');
      add('sph', -1.3, 3.2, 0.9, [0.55, 0.55, 0.45], '#d8e07a');
    } else if (kind === 'bomber') {
      for (var i = 0; i < 6; i++) {
        var a = -0.9 + i * 0.36;
        add('cyl', Math.sin(a) * 1.0, 3.3, Math.cos(a) * 0.62 + 0.05, [0.32, 1.2, 0.32], '#c82a1a');
      }
      add('box', 0, 3.75, 0.62, [2.0, 0.18, 0.2], '#2a2a2a');
      add('box', 0.25, 3.0, 0.78, [0.5, 0.4, 0.16], '#2a2a2a');
    } else if (kind === 'brute') {
      // one arm grown into a club
      add('rbox', -1.65, 2.6, 0.3, [1.5, 2.6, 1.5], '#4f7a3a', { k: 'arm' });
      add('sph', -1.75, 1.4, 0.6, [1.6, 1.4, 1.6], '#3f6a2a');
    } else if (kind === 'spitter') {
      add('box', 0, 4.1, 0.8, [0.3, 0.6, 0.1], '#b6ff4a', { m: 'neon' });
    } else if (kind === 'riot') {
      // the shield, carried in front on the left arm
      add('box', 0.85, 2.7, 1.25, [1.9, 3.6, 0.22], '#20283a', { m: 'metal' });
      add('box', 0.85, 3.4, 1.37, [1.5, 0.6, 0.04], '#c8d0d8', { dec: 't~POLICE~#20283a~#f2f3f3~4.50' });
    } else if (kind === 'hive') {
      var lumps = [[0.7, 3.4, 0.7], [-0.6, 3.0, 0.8], [0.2, 2.4, 0.9], [-1.0, 3.7, 0.0],
                   [0.9, 2.8, -0.5], [0.1, 3.8, -0.8], [-0.4, 2.3, -0.8]];
      lumps.forEach(function (l, n) {
        add('sph', l[0], l[1], l[2], [1.1 + n % 3 * 0.25, 0.9 + n % 2 * 0.3, 1.0],
            n % 2 ? '#e8a01a' : '#c88a1a');
      });
      if (fx && Math.random() < 0.15) {
        fx({ p: local(origin, yaw, 0, 4.2, 0),
          v: [(Math.random() - 0.5) * 3, Math.random() * 2, (Math.random() - 0.5) * 3],
          life: 0.8, size: 0.18, grow: 0, gravity: 0, blend: 'normal', shape: 'spark',
          colors: ['#1a1a1a', '#e8a01a'] });
      }
    } else if (kind === 'tank') {
      // shoulders like boulders and a back hunched over them
      add('rbox', 0, 3.85, -0.2, [3.6, 1.6, 2.0], '#5a7a4a');
      add('sph', 1.55, 3.7, 0, [1.7, 1.7, 1.7], '#4f6f40');
      add('sph', -1.55, 3.7, 0, [1.7, 1.7, 1.7], '#4f6f40');
      add('rbox', 1.7, 2.2, 0.4, [1.4, 2.4, 1.4], '#5a7a4a');
      add('rbox', -1.7, 2.2, 0.4, [1.4, 2.4, 1.4], '#5a7a4a');
      if (z.anim === A.THROW) add('rbox', 0, 6.4, 0.3, [2.4, 2.0, 2.2], '#7a6a5a');
    } else if (kind === 'captain') {
      if (fx && Math.random() < 0.25) {
        fx({ p: local(origin, yaw, -0.9, 2.0, 1.2),
          v: [0, 1.5, 0], life: 0.9, size: 0.5, grow: 1.2, gravity: 0.5, blend: 'add',
          shape: 'puff', colors: ['#b6ff4a', '#2a6a10'] });
      }
    } else if (kind === 'mannequin') {
      var look = mannequinLook(z.variant);
      if (look.extra === 'dress') {
        // the evening dress the window had it in, flared below the waist
        add('cone', 0, 1.75, 0.02, [2.7, 1.9, 2.1], '#7a1626');
      } else if (look.extra === 'tape') {
        // a tailor's tape round the neck, hanging down either side
        add('box', 0.55, 3.9, 0.56, [0.16, 1.5, 0.04], '#e8c81a');
        add('box', -0.55, 3.7, 0.56, [0.16, 1.9, 0.04], '#e8c81a');
      } else if (look.extra === 'sash') {
        add('box', 0, 3.25, 0.55, [0.42, 2.9, 0.06], '#c81e1e',
            { r: [lean * 0.6, yaw, 0.72], dec: 't~SALE~#c81e1e~#f2f3f3~4.50' });
      }
      // the green getting out through the cracks in its chest
      var front = look.female ? [0.51, 0.465] : [0.545, 0.545];
      add('box', -0.42, 3.55, front[0], [0.05, 0.62, 0.02], '#9ad84a', { m: 'neon', r: [lean * 0.6, yaw, 0.35] });
      add('box', 0.3, 2.85, front[1], [0.04, 0.48, 0.02], '#9ad84a', { m: 'neon', r: [lean * 0.6, yaw, -0.5] });
    } else if (kind === 'screamer' && z.screamAt && time - z.screamAt < 1.8) {
      var ring = (time - z.screamAt) * 22;
      add('torus', 0, 4.6, 0, [ring, 0.3, ring], '#e8e8f8', { a: Math.max(0, 0.6 - (time - z.screamAt) * 0.33) });
    }
  }

  /* Where a limb part's two ends are: its own y axis, turned the way the
     renderer turns it (yaw, then pitch, then roll). */
  function limbEnds(part) {
    var r = part.r || [0, 0, 0];
    var sx = Math.sin(r[0]), cx = Math.cos(r[0]);
    var sz = Math.sin(r[2]), cz = Math.cos(r[2]);
    var sy = Math.sin(r[1]), cy = Math.cos(r[1]);
    var ux = -sz, uy = cz * cx, uz = cz * sx;
    var wx = ux * cy + uz * sy, wz = -ux * sy + uz * cy;
    var h = part.s[1] / 2, p = part.p;
    return { up: [wx, uy, wz],
             top: [p[0] + wx * h, p[1] + uy * h, p[2] + wz * h],
             bottom: [p[0] - wx * h, p[1] - uy * h, p[2] - wz * h] };
  }

  /* A Mannequin's joints, on the limbs the rig just built (one part a limb:
     no Mannequin's outfit has half sleeves or cut-off trousers).  A bare
     limb comes apart into two with a ball between, at the elbow or the knee,
     and another ball rounds off the shoulder or the hip; a clothed one stays
     as it is.  Then its head is cocked to wherever it last snapped to, and
     the armless one loses its left arm, leaving a socket. */
  function mannequinJoints(parts, z, look, clock) {
    var yaw = z.yaw;
    var extra = [];
    var keep = [];
    function ball(at, w, k) {
      extra.push({ t: 'sph', p: at, s: [w * k, w * k, w * k], c: look.joint, r: [0, yaw, 0] });
    }
    for (var i = 0; i < parts.length; i++) {
      var part = parts[i];
      var limb = part.k === 'arm' || part.k === 'leg';
      if (!limb || part.t !== 'rlimb') {
        keep.push(part);
        continue;
      }
      var ends = limbEnds(part);
      var side = rotY(ends.top[0] - z.pos[0], ends.top[2] - z.pos[2], -yaw)[0];
      var w = Math.max(part.s[0], part.s[2]);
      if (look.armless && part.k === 'arm' && side > 0) {
        // the socket: a ball with the green showing in its open end
        var out = rotY(1, 0, yaw);
        var rim = [ends.top[0] + out[0] * w * 0.44, ends.top[1], ends.top[2] + out[1] * w * 0.44];
        extra.push({ t: 'sph', p: ends.top, s: [w * 0.92, w * 0.92, w * 0.92], c: look.joint, r: [0, yaw, 0] });
        extra.push({ t: 'cyl', p: rim, s: [w * 0.55, 0.06, w * 0.55], c: '#6fc23a', m: 'neon',
                     r: [0, yaw, -1.5708] });
        continue;
      }
      if (part.c !== look.skin) {
        keep.push(part);
        continue;
      }
      var u = ends.up, len = part.s[1], off = len * 0.28;
      var upper = Object.assign({}, part, {
        p: [part.p[0] + u[0] * off, part.p[1] + u[1] * off, part.p[2] + u[2] * off],
        s: [part.s[0], len * 0.44, part.s[2]] });
      var lower = Object.assign({}, part, {
        p: [part.p[0] - u[0] * off, part.p[1] - u[1] * off, part.p[2] - u[2] * off],
        s: [part.s[0] * 0.94, len * 0.44, part.s[2] * 0.94] });
      keep.push(upper, lower);
      ball(part.p, w, 0.84);
      ball(ends.top, w, part.k === 'arm' ? 1.04 : 0.96);
    }
    // the head, cocked: a new angle every so often, snapped to, not turned
    var n = Math.floor(clock * 1.3 + (z.seed || 0) * 7);
    var tilt = (hash(n, z.seed) - 0.5) * 0.85;
    var nod = (hash(n + 17, z.seed) - 0.5) * 0.35;
    if (z.anim === A.ATTACK) tilt *= 1.6;
    for (var j = 0; j < keep.length; j++) {
      if (keep[j].k === 'head') {
        var hr = keep[j].r || [0, yaw, 0];
        keep[j].r = [hr[0] + nod, hr[1], hr[2] + tilt];
      }
    }
    parts.length = 0;
    Array.prototype.push.apply(parts, keep);
    Array.prototype.push.apply(parts, extra);
    return parts;
  }

  /* A repeatable 0..1 from a whole number and a seed. */
  function hash(n, seed) {
    var v = Math.sin(n * 12.9898 + (seed || 0) * 78.233) * 43758.5453;
    return v - Math.floor(v);
  }

  function mite(z, time, deathAge) {
    var out = [];
    var pos = z.pos, yaw = z.yaw;
    var y = pos[1] + 0.7 - (deathAge ? Math.min(0.6, deathAge) : 0);
    out.push({ t: 'sph', p: [pos[0], y, pos[2]], s: [1.4, 0.9, 1.8], c: '#c88a1a',
               r: [0, yaw, 0] });
    var head = local([pos[0], y, pos[2]], yaw, 0, 0.2, 1.0);
    out.push({ t: 'sph', p: head, s: [0.7, 0.6, 0.6], c: '#2a1a0a', r: [0, yaw, 0] });
    for (var i = 0; i < 6; i++) {
      var side = i < 3 ? 1 : -1;
      var along = (i % 3 - 1) * 0.5;
      var leg = local([pos[0], y - 0.3, pos[2]], yaw, side * 0.95, 0, along);
      var wiggle = deathAge ? 0 : Math.sin(time * 30 + i) * 0.25;
      // a positive roll lifts a part's +x end, so each leg is rolled the
      // way that puts its outer end -- the foot -- down on the ground and
      // its inner end up into the body
      out.push({ t: 'box', p: leg, s: [0.9, 0.12, 0.12], c: '#1a1a1a',
                 r: [0, yaw, -side * (0.6 + wiggle)] });
    }
    return out;
  }

  /* Every part of one infected, ready to push.

     ``z`` is anything with kind, variant, pos, yaw, anim, flags, seed, born
     and a ``memory`` object of its own (the pose cross-fade lives there);
     ``deathAge`` is seconds since it died (0 while it lives).  ``fx`` is
     handed particle specs for the few kinds that trail something, and may
     be null. */
  function build(z, area, time, dt, deathAge, dummy, fx) {
    var kind = z.kind;
    var flags = z.flags || 0;
    var scale = SCALE[kind] || 1;
    var pos = z.pos;
    if (kind === 'mite') return mite(z, time, deathAge);
    var desc = descriptorFor(kind, area, z.variant);
    var anim = z.anim;
    var state = anim === A.RUN || anim === A.CHARGE ? 'run'
      : (anim === A.ATTACK || anim === A.WALK || anim === A.CLIMB ? 'walk' : 'idle');
    if (dummy) state = 'idle';
    // a Mannequin's limbs keep stop-motion time: nine poses a second, held
    // in between, while the body itself glides on
    var dummyShell = kind === 'mannequin';
    var clock = dummyShell ? Math.floor((time + (z.seed || 0)) * 9) / 9 : time;
    var t = clock * (kind === 'runner' ? 1.15 : 0.8) + (z.seed || 0) * 10;
    var pose = Avatar.smoothPose(z.memory, deathAge ? 'idle' : state, t, 0, desc, dt);
    pose = Object.assign({}, pose);
    var reach = -1.45 + Math.sin(t * 3.1) * 0.12;
    pose.armL = reach + Math.sin(t * 2.3) * 0.08;
    pose.armR = reach - Math.sin(t * 2.3) * 0.08;
    pose.lean = (pose.lean || 0) + 0.16;
    var yOffset = 0;
    var tilt = 0;
    switch (anim) {
      case A.RUN:
        pose.armL = -1.15 + Math.sin(t * 11) * 0.5;
        pose.armR = -1.15 - Math.sin(t * 11) * 0.5;
        pose.lean += 0.25;
        break;
      case A.ATTACK:
        pose.armR = -1.7 + Math.sin(time * 12 + z.seed * 5) * 0.9;
        pose.armL = -1.5 - Math.sin(time * 12 + z.seed * 5) * 0.7;
        pose.lean += 0.12;
        break;
      case A.LEAP:
      case A.PIN:
        pose.armL = pose.armR = -2.3;
        pose.legL = -0.9; pose.legR = 0.6;
        pose.lean += 0.7;
        if (anim === A.PIN) {
          pose.armR = -2.0 + Math.sin(time * 16) * 0.6;
          pose.armL = -2.0 - Math.sin(time * 16) * 0.6;
          yOffset = -1.2;
        }
        break;
      case A.SCREAM:
        pose.armL = -0.5; pose.armR = -0.5;
        pose.armLZ = 1.1; pose.armRZ = -1.1;
        pose.lean = -0.3;
        break;
      case A.STUN:
        pose.armL = -0.3; pose.armR = -0.4;
        pose.lean = Math.sin(time * 9) * 0.18 - 0.1;
        break;
      case A.CLIMB:
        pose.armL = -2.9 + Math.sin(time * 9) * 0.4;
        pose.armR = -2.9 - Math.sin(time * 9) * 0.4;
        pose.lean = -0.1;
        break;
      case A.THROW:
        pose.armL = pose.armR = -3.0;
        pose.lean = -0.2;
        break;
      case A.SLAM:
        pose.armL = pose.armR = -2.6 + Math.sin(time * 14) * 1.2;
        break;
      case A.RISE:
        yOffset = -Math.max(0, 1 - (time - (z.born || 0)) / 1.4) * 5.0;
        pose.armL = pose.armR = -2.6;
        break;
      case A.SPIT:
        pose.lean = -0.25;
        pose.armL = pose.armR = -0.6;
        break;
      case A.CHARGE:
        pose.lean += 0.45;
        if (kind === 'brute') { pose.armR = -0.9; pose.armL = -0.2; }
        break;
      case A.GUARD:
        if (kind === 'ronin') { pose.armR = -1.25; pose.armL = -1.0; }
        break;
      default: break;
    }
    if (kind === 'tank') {
      pose.lean += 0.12;
      if (anim !== A.ATTACK && anim !== A.THROW && anim !== A.SLAM) {
        pose.armL = -0.4 + Math.sin(t * 4) * 0.3;
        pose.armR = -0.4 - Math.sin(t * 4) * 0.3;
        pose.armLZ = 0.35; pose.armRZ = -0.35;
      }
    }
    if (kind === 'captain' && anim !== A.SCREAM) {
      pose.armR = -1.1;
    }
    if (dummyShell && !deathAge) {
      // no hunch, no sway: stood up straight, the arms locked
      var jerk = hash(Math.floor(clock * 9), z.seed) - 0.5;
      pose.lean = anim === A.RUN ? 0.14 : 0.04;
      pose.armLZ = 0; pose.armRZ = 0;
      if (anim === A.ATTACK) {
        // a chop, both arms at once, from one held pose to the other
        var up = Math.floor(clock * 4 + (z.seed || 0) * 3) % 2 === 0;
        pose.armL = pose.armR = up ? -2.7 : -1.1;
        pose.lean = up ? -0.05 : 0.22;
      } else if (anim === A.RUN) {
        // a sprint with the arms pinned straight down at its sides
        pose.armL = 0.04 + jerk * 0.18;
        pose.armR = 0.04 - jerk * 0.18;
      } else if (anim === A.WALK || anim === A.CLIMB) {
        pose.armL = pose.armR = -1.55 + jerk * 0.06;
      }
    }
    if (deathAge) {
      // falling over: a quick topple, a bounce, then sinking into the ground
      var f = Math.min(1, deathAge / 0.55);
      tilt = (z.fall || 1.4) * (f * f);
      if (deathAge > 2.2) yOffset = -(deathAge - 2.2) * 3.0;
    }
    var holding = null;
    if (kind === 'burrower') holding = PICKAXE;
    else if (kind === 'ronin') holding = KATANA;
    else if (kind === 'captain') holding = LANTERN;
    var origin = [pos[0], pos[1] + yOffset, pos[2]];
    var parts = Avatar.build(desc, { position: origin, yaw: z.yaw, pitch: 0, time: time,
                                     pose: pose, holding: holding });
    dressExtras(parts, kind, origin, z, time, pose, fx);
    if (dummyShell) mannequinJoints(parts, z, mannequinLook(z.variant), clock);
    scaleParts(parts, origin, scale);
    if (tilt) tiltParts(parts, origin, z.yaw, tilt);
    var fade = 1;
    if (deathAge && z.gone) fade = Math.max(0, 1 - deathAge / 0.6);
    if (fade < 1) parts.forEach(function (p) { p.a = fade; });
    if (flags & F.ENRAGED && !deathAge) {
      parts.forEach(function (p) { if (p.k === 'head') p.m = 'neon'; });
    }
    return parts;
  }

  /* The fused vest's blinking light, for the Game View. */
  function fuseLight(z) {
    var scale = SCALE[z.kind] || 1;
    return local(z.pos, z.yaw, 0, 4.0 * scale, 1.0 * scale);
  }

  global.Zombies = {
    KINDS: KINDS, NAMES: NAMES, BOX: BOX, SCALE: SCALE, ANIM: A, FLAGS: F,
    descriptorFor: descriptorFor, build: build, fuseLight: fuseLight, mannequinLook: mannequinLook,
    tiltParts: tiltParts, scaleParts: scaleParts, local: local,
    wardrobe: wardrobe, dress: DRESS
  };
})(window);
