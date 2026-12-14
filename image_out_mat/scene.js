/* Blockhaven key art: "Best Friends, Golden Hour".

   Seven friends leap into the air together on a hilltop at golden hour,
   their pets leaping, flying and twirling with them, confetti everywhere.
   Every character is the game's own -- Avatar.build() and Pet.build() from
   static/js/engine -- wearing real catalogue items in their own colours.
   The seven company colours are the players' skins, one each; the pets are
   in their species' own colours with real pet wardrobe items.  The world
   around them is built from the same studded plastic as the game.

   The rig is the game's rig; what this file adds is posing on top of it:
   a head that tilts and turns on the neck, a chest that bends at the waist,
   a whole body that leans and leaves the ground, arms aimed at points in
   the world through the rig's own swing and roll, friends' hands solved to
   meet, and pets placed so that their hands land in their owners'. */
(function (global) {
  'use strict';

  // ================================================================ palette
  // the company colours: the players' skins
  var C = {
    plum: '#8E3560', gold: '#836D1C', olive: '#5D4F19', neon: '#0FFF03',
    cyan: '#00E4FF', navy: '#3D4865', taupe: '#9B8C74'
  };

  // ================================================================ items
  var ITEMS = global.BH_ITEMS || {};
  function clone(o) { return JSON.parse(JSON.stringify(o)); }
  /* A catalogue item exactly as the game ships it (a copy, so nothing a
     builder does to it can leak between characters). */
  function item(id) {
    var src = ITEMS[id];
    if (!src) { console.log('missing item ' + id); return null; }
    return { item_id: id, slot: src.slot, data: clone(src.data) };
  }

  // ================================================================ maths
  function eulerMatrix(r) {
    var cx = Math.cos(r[0]), sx = Math.sin(r[0]);
    var cy = Math.cos(r[1]), sy = Math.sin(r[1]);
    var cz = Math.cos(r[2]), sz = Math.sin(r[2]);
    return [cy * cz + sy * sx * sz, cx * sz, -sy * cz + cy * sx * sz,
            -cy * sz + sy * sx * cz, cx * cz, sy * sz + cy * sx * cz,
            sy * cx, -sx, cy * cx];
  }
  function mul(a, b) {
    var out = new Array(9);
    for (var col = 0; col < 3; col++) {
      for (var row = 0; row < 3; row++) {
        out[col * 3 + row] = a[row] * b[col * 3] + a[3 + row] * b[col * 3 + 1] +
                             a[6 + row] * b[col * 3 + 2];
      }
    }
    return out;
  }
  function matrixEuler(m) {
    var sx = -m[7];
    if (sx > 0.999999 || sx < -0.999999) {
      return [sx > 0 ? Math.PI / 2 : -Math.PI / 2, Math.atan2(-m[2], m[0]), 0];
    }
    return [Math.asin(sx), Math.atan2(m[6], m[8]), Math.atan2(m[1], m[4])];
  }
  function apply(m, v) {
    return [m[0] * v[0] + m[3] * v[1] + m[6] * v[2],
            m[1] * v[0] + m[4] * v[1] + m[7] * v[2],
            m[2] * v[0] + m[5] * v[1] + m[8] * v[2]];
  }
  function transpose(m) { return [m[0], m[3], m[6], m[1], m[4], m[7], m[2], m[5], m[8]]; }
  function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function scale(a, k) { return [a[0] * k, a[1] * k, a[2] * k]; }
  function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  /* yaw, then pitch, then roll -- the renderer's own order */
  function rot(y, x, z) { return eulerMatrix([x || 0, y || 0, z || 0]); }

  /* Turn parts by ``m`` about ``pivot`` (and then move them by ``move``). */
  function turn(parts, m, pivot, move) {
    move = move || [0, 0, 0];
    parts.forEach(function (p) {
      var d = apply(m, sub(p.p, pivot));
      p.p = add(add(pivot, d), move);
      p.r = matrixEuler(mul(m, eulerMatrix(p.r || [0, 0, 0])));
    });
  }

  // ================================================================ avatars
  /* Build one player.  spec:
       body      'male' | 'female'
       skin      the colour of head, arms (and legs under shorts)
       colors    {torso, hips, left_leg, right_leg} under the clothes
       items     {face, hair, hat, shirt, pants, belt, back}
       at        [x, y, z] of the feet (y -1.35 sits on the ground)
       yaw       turn of the whole body
       lean      [forward, sideways] lean of the whole body about the feet
       chest     [yaw, pitch, roll] bend at the waist
       head      [yaw, pitch, roll] on the neck
       stance    extra pose fields (hipShift, hipRoll, hipTwist, legPinch ...)
       legs      [left swing, right swing]
       sit       true: legs out in front, flat on the ground
       armL/armR {target:[x,y,z]} in the world, or {swing, roll}           */
  function buildAvatar(spec) {
    var desc = {
      body_type: spec.body,
      colors: {
        head: spec.skin, left_arm: spec.skin, right_arm: spec.skin,
        torso: (spec.colors && spec.colors.torso) || spec.skin,
        hips: (spec.colors && spec.colors.hips) || spec.skin,
        left_leg: (spec.colors && spec.colors.legs) || spec.skin,
        right_leg: (spec.colors && spec.colors.legs) || spec.skin
      },
      items: spec.items || {}
    };
    var body = Avatar.body(desc);
    var F = avatarFrame(spec);
    var pose = { armL: 0, armR: 0, legL: 0, legR: 0, armLZ: 0.07, armRZ: -0.07, lean: 0, bob: 0,
                 hipShift: 0, hipRoll: 0, hipTwist: 0, legPinch: 0, legRoll: 0,
                 torsoShift: 0, torsoTwist: 0, chestRoll: 0 };
    if (spec.body === 'female') {
      pose.hipShift = -0.035; pose.hipRoll = 0.032; pose.hipTwist = -0.022;
      pose.legPinch = 0.03; pose.legRoll = 0.02;
    }
    if (spec.stance) Object.keys(spec.stance).forEach(function (k) { pose[k] = spec.stance[k]; });
    if (spec.sit) { pose.legL = -1.5; pose.legR = -1.5; }
    if (spec.legs) { pose.legL = spec.legs[0]; pose.legR = spec.legs[1]; }
    var at = F.at, Rb = F.Rb, Rc = F.Rc, Rh = F.Rh, waist = F.waist, neck = F.neck;
    var upperWorld = F.upperWorld, RbcT = F.RbcT;
    function aim(side, a) {
      if (!a) return;
      var swing, roll;
      if (a.target) {
        var shoulder = [side * body.arm.x, body.arm.pivotY, 0];
        var d = apply(RbcT, norm(sub(a.target, upperWorld(shoulder))));
        roll = Math.asin(Math.max(-1, Math.min(1, d[0])));
        swing = Math.atan2(-d[2], -d[1]);
        if (a.swingAdd) swing += a.swingAdd;
        if (a.rollAdd) roll += a.rollAdd;
      } else {
        swing = a.swing || 0; roll = a.roll || 0;
      }
      if (side < 0) { pose.armR = swing; pose.armRZ = roll; }
      else { pose.armL = swing; pose.armLZ = roll; }
    }
    aim(-1, spec.armR);
    aim(1, spec.armL);
    var parts = Avatar.build(desc, { position: [0, 0, 0], yaw: 0, pose: pose, time: 0 });
    // which part belongs where: the hat and the back item carry no key, so
    // they are counted off after the hair, in the order the rig adds them
    var lastBody = -1;
    parts.forEach(function (p, i) { if (p.k === 'leg' || p.k === 'foot') lastBody = i; });
    var i = lastBody + 1;
    while (i < parts.length && parts[i].k === 'hair') i++;
    var hat = desc.items.hat, back = desc.items.back;
    var hatN = hat && hat.data && hat.data.parts ? hat.data.parts.length : 0;
    var backN = back && back.data && back.data.parts ? back.data.parts.length : 0;
    var headSet = [], upperSet = [], all = parts;
    parts.forEach(function (p, idx) {
      var group;
      if (p.k === 'head' || p.k === 'hair') group = 'head';
      else if (p.k === 'hips' || p.k === 'leg' || p.k === 'foot') group = 'lower';
      else if (!p.k && idx >= i && idx < i + hatN) group = 'head';
      else group = 'upper';
      if (group === 'head') { headSet.push(p); upperSet.push(p); }
      else if (group === 'upper') upperSet.push(p);
      p.layer = 1;
    });
    turn(headSet, Rh, neck);
    turn(upperSet, Rc, waist);
    turn(all, Rb, [0, 0, 0], at);
    parts.name = spec.name;
    // where the hands ended up, for anything that wants to hold on
    parts.hand = function (side) {
      var sw = side < 0 ? pose.armR : pose.armL, rl = side < 0 ? pose.armRZ : pose.armLZ;
      var len = body.arm.size[1];
      var local = [side * body.arm.x + len * Math.sin(rl),
                   body.arm.pivotY - len * Math.cos(rl) * Math.cos(sw),
                   -len * Math.cos(rl) * Math.sin(sw)];
      return upperWorld(local);
    };
    parts.headTop = add(at, apply(Rb, add(waist, apply(Rc, sub(add(neck, apply(Rh, [0, 5.4 - neck[1], 0])), waist)))));
    return parts;
  }

  /* Where a player's body is: the transforms buildAvatar will use, worked
     out before it builds, so two friends' hands can be made to meet. */
  function avatarFrame(spec) {
    var body = Avatar.body(spec.body);
    var at = spec.at || [0, 0, 0];
    var lean = spec.lean || [0, 0];
    var Rb = mul(rot(spec.yaw || 0), rot(0, lean[0], lean[1]));
    var ch = spec.chest || [0, 0, 0];
    var Rc = rot(ch[0], ch[1], ch[2]);
    var hd = spec.head || [0, 0, 0];
    var Rh = rot(hd[0], hd[1], hd[2]);
    var waist = [0, body.waistLine, 0];
    var neck = [0, body.head.neck.y + body.head.neck.size[1] / 2, 0];
    function upperWorld(p) { return add(at, apply(Rb, add(waist, apply(Rc, sub(p, waist))))); }
    return {
      body: body, at: at, Rb: Rb, Rc: Rc, Rh: Rh, waist: waist, neck: neck,
      upperWorld: upperWorld, RbcT: transpose(mul(Rb, Rc)),
      shoulder: function (side) { return upperWorld([side * body.arm.x, body.arm.pivotY, 0]); },
      armLength: body.arm.size[1]
    };
  }
  /* Two friends holding hands: the point both arms reach, above the line
     between their shoulders (and a touch toward the camera). */
  function joinHands(a, sideA, b, sideB, forward) {
    var fa = avatarFrame(a), fb = avatarFrame(b);
    var A = fa.shoulder(sideA), B = fb.shoulder(sideB);
    var la = fa.armLength * 0.96, lb = fb.armLength * 0.96;
    var d = sub(B, A), dist = Math.hypot(d[0], d[1], d[2]);
    var u = scale(d, 1 / dist);
    var up = norm([0, 1, forward || 0.25]);
    var v = norm(sub(up, scale(u, dot3(up, u))));
    var along = Math.max(0, Math.min(dist, (la * la - lb * lb + dist * dist) / (2 * dist)));
    var h = Math.sqrt(Math.max(0, la * la - along * along));
    var H = add(add(A, scale(u, along)), scale(v, h));
    a[sideA < 0 ? 'armR' : 'armL'] = { target: H };
    b[sideB < 0 ? 'armR' : 'armL'] = { target: H };
    return H;
  }
  function dot3(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

  // ================================================================ pets
  /* A pet's pose: the named action at its moment, then the overrides. */
  function petPose(spec) {
    var pet = { species: spec.species };
    var pose = Pet.act(spec.act || 'idle', spec.t || 0.5);
    var sp = Pet.species(pet);
    if (sp.eyes && pose.eyes === 'open') pose.eyes = sp.eyes;
    if (sp.mouth && pose.mouth === 'smile') pose.mouth = sp.mouth;
    if (spec.pose) Object.keys(spec.pose).forEach(function (k) { pose[k] = spec.pose[k]; });
    return pose;
  }
  /* Where her hand is, in her own frame: the same bones Pet.build() hangs
     her arm from (root, hips, torso, shoulder, hand). */
  function petHandLocal(pose, side) {
    var B = Pet.B, PI = Math.PI;
    function child(parent, offset, r) {
      var o = apply(parent.m, offset);
      var m = (r && (r[0] || r[1] || r[2])) ? mul(parent.m, eulerMatrix(r)) : parent.m;
      return { t: add(parent.t, o), m: m };
    }
    var sit = Math.max(0, Math.min(1, pose.sit || 0)), lie = Math.max(0, Math.min(1, pose.lie || 0));
    var lift = (pose.bob || 0) + (pose.float || 0) - sit * (B.pelvisY - 0.30);
    var root = { t: [0, 0, 0], m: eulerMatrix([0, pose.spin || 0, 0]) };
    var hips = child(root, [0, B.pelvisY + lift - lie * 0.46, lie * 0.5],
                     [(pose.lean || 0) * 0.35 + lie * PI * 0.5, pose.hipTwist || 0, (pose.roll || 0) * 0.4]);
    var torso = child(hips, [0, B.waistY - B.pelvisY, 0],
                      [(pose.lean || 0) * 0.65, pose.twist || 0, (pose.roll || 0) * 0.6]);
    var a1 = side < 0 ? pose.armR : pose.armL, a2 = side < 0 ? pose.armRZ : pose.armLZ;
    var arm = child(torso, [side * B.armX, B.shoulderY - B.waistY, 0],
                    [a1 || 0, 0, side * (B.armRest + (a2 || 0))]);
    return child(arm, [0, -B.arm[1] - 0.02, 0], null).t;
  }
  /* Build one pet.  spec: species, items, act, t, pose overrides, at, yaw,
     tilt [pitch, roll]; or hand: {side, to: [x,y,z]} to put her hand there. */
  function buildPet(spec) {
    var pet = { species: spec.species, items: spec.items || {}, tags: [] };
    if (spec.colors) pet.colors = spec.colors;
    var pose = petPose(spec);
    var tilt = spec.tilt || [0, 0];
    var R = mul(rot(spec.yaw || 0), rot(0, tilt[0], tilt[1]));
    var at = spec.at || [0, 0, 0];
    if (spec.hand) at = sub(spec.hand.to, apply(R, petHandLocal(pose, spec.hand.side)));
    var parts = Pet.build(pet, { position: [0, 0, 0], yaw: 0, pose: pose, time: spec.t || 0.5 });
    turn(parts, R, [0, 0, 0], at);
    parts.forEach(function (p) { p.layer = 1; });
    parts.at = at;
    return parts;
  }

  // ================================================================ the cast
  /* The company colours are the players' skins -- one each, all seven.
     Everything they wear is a real catalogue item, in its own colours. */
  var SKIN = { cyan: C.cyan, neon: C.neon, plum: C.plum, gold: C.gold, olive: C.olive,
               navy: C.navy, taupe: C.taupe };
  function outfits() {
    return {
      cyan:  { body: 'male', face: 'face_ea22_egg_cited', hair: 'hair_crop', hat: 'hat_headphones',
               shirt: 'shirt_ny25_synth_jacket', pants: 'pants_neon', belt: 'belt_neon' },
      neon:  { body: 'female', face: 'face_sp22_lucky_wink', hair: 'hair_bob',
               shirt: 'shirt_hoodie_blue', pants: 'pants_jl23_jorts' },
      plum:  { body: 'female', face: 'face_ny26_countdown_cheer', hair: 'hair_waves',
               hat: 'hat_ea22_flower_crown', shirt: 'shirt_sp25_aran_jumper',
               pants: 'pants_sp24_saffron_kilt' },
      gold:  { body: 'male', face: 'face_grin', hair: 'hair_afro', shirt: 'shirt_ea24_hatchery_flannel',
               pants: 'pants_jeans', belt: 'belt_leather', back: 'back_backpack' },
      olive: { body: 'male', face: 'face_ny25_pixel_smile', hair: 'hair_quiff', hat: 'hat_beanie',
               shirt: 'shirt_stripes', pants: 'pants_cargo', belt: 'belt_rope' },
      navy:  { body: 'male', face: 'face_jl24_starry_eyed', hair: 'hair_crop', hat: 'hat_jl23_straw_hat',
               shirt: 'shirt_hawaiian', pants: 'pants_shorts' },
      taupe: { body: 'female', face: 'face_xm22_rosy_cheeks', hair: 'hair_buns',
               shirt: 'shirt_sp23_rainbow_jumper', pants: 'pants_ea22_zigzag_dungarees' }
    };
  }
  function dressed(key) {
    var o = outfits()[key], items = {};
    ['face', 'hair', 'hat', 'shirt', 'pants', 'belt', 'back'].forEach(function (slot) {
      if (o[slot]) items[slot] = item(o[slot]);
    });
    // bare legs below a pair of shorts are the player's own skin
    if (items.pants && items.pants.data.skin && o.pants === 'pants_shorts') items.pants.data.skin = SKIN[key];
    return { body: o.body, skin: SKIN[key], items: items };
  }
  /* The pets in their own species colours, each with her own real things. */
  function petItems() {
    function set(list) {
      var o = {};
      list.forEach(function (id) { var it = item(id); if (it) o[it.slot.replace('pet_', '')] = it; });
      return o;
    }
    return {
      fern: set(['pet_hat_straw', 'pet_pin_daisy']),
      ember: set(['pet_face_stars', 'pet_neck_scarf']),
      luna: set(['pet_back_wings', 'pet_pin_moon']),
      mochi: set(['pet_neck_bell', 'pet_face_stickers']),
      pixel: set(['pet_back_jetpack'])
    };
  }

  /* A lineup, for choosing outfits: every player and every pet in a row. */
  function lookbook(parts) {
    var keys = ['cyan', 'neon', 'plum', 'gold', 'olive', 'navy', 'taupe'];
    keys.forEach(function (k, i) {
      var d = dressed(k);
      buildAvatar({ body: d.body, skin: d.skin, items: d.items, at: [-10.5 + i * 3.5, 0, 0],
                    yaw: 0.25 }).forEach(function (p) { parts.push(p); });
    });
    var PI = petItems();
    ['fern', 'ember', 'luna', 'mochi', 'pixel'].forEach(function (sp, i) {
      buildPet({ species: sp, items: PI[sp], act: 'idle', at: [-7 + i * 3.5, 0, 4.5], yaw: 0.25 })
        .forEach(function (p) { parts.push(p); });
    });
    return {};
  }

  // ================================================================ the world
  function Builder(list) { this.parts = list; this.at(0, 0, 0, 0, 1); }
  Builder.prototype.at = function (x, y, z, yaw, k) {
    this.o = [x, y, z]; this.yaw = yaw || 0; this.k = k === undefined ? 1 : k;
    this.c = Math.cos(this.yaw); this.s = Math.sin(this.yaw);
    return this;
  };
  Builder.prototype.add = function (t, x, y, z, sx, sy, sz, col, o) {
    var k = this.k;
    x *= k; y *= k; z *= k;
    var p = { t: t, p: [this.o[0] + x * this.c + z * this.s, this.o[1] + y,
                        this.o[2] - x * this.s + z * this.c],
              s: [sx * k, sy * k, sz * k], c: col };
    var r = o && o.r;
    p.r = [r ? r[0] : 0, (r ? r[1] : 0) + this.yaw, r ? r[2] : 0];
    if (o) {
      if (o.st) p.st = 1;
      if (o.m) p.m = o.m;
      if (o.a !== undefined) p.a = o.a;
      if (o.glow) p.glow = o.glow;
      if (o.noShadow) p.noShadow = 1;
      if (o.dec) p.dec = o.dec;
      if (o.dw) p.dw = o.dw;
    }
    this.parts.push(p);
    return p;
  };
  Builder.prototype.box = function (x, y0, z, sx, sy, sz, col, o) {
    return this.add((o && o.t) || 'box', x, y0 + sy / 2, z, sx, sy, sz, col, o);
  };

  var GRASS = '#67a64a', GRASS2 = '#5d9c43', GRASS_FAR = '#79a85a', DIRT = '#7b5a3c',
      TRUNK = '#6e4a2c', WOOD = '#9a6a3c', WHITE = '#f2efe6', STONE = '#a7a9a8';
  var LEAF = ['#5f9d3c', '#6aa944', '#78b04a', '#8fb546'];
  var PINE = ['#2f7b40', '#357f45', '#2b6f3a'];
  var FLOWER = ['#e86aa0', '#f4c84a', '#fbf4e6', '#b48cf0', '#ff9a66', '#e85d7a'];

  function mulberry(seed) {
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var t = Math.imul(seed ^ seed >>> 15, 1 | seed);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }

  function ballTree(B, x, y, z, k, r, leaf) {
    B.at(x, y, z, r() * 6.28, k);
    B.add('cyl', 0, 2.4, 0, 1.3, 4.8, 1.3, TRUNK);
    B.add('cyl', 0.5, 4.4, 0, 0.5, 2.2, 0.5, TRUNK, { r: [0, 0, -0.6] });
    var col = leaf || LEAF[Math.floor(r() * LEAF.length)];
    B.add('sph', 0, 8.0, 0, 7.6, 6.8, 7.6, col);
    B.add('sph', 2.4, 7.0, 1.2, 4.4, 3.8, 4.4, col);
    B.add('sph', -2.2, 7.3, -1.0, 4.6, 4.0, 4.6, col);
  }
  function pine(B, x, y, z, k, r) {
    B.at(x, y, z, r() * 6.28, k);
    var col = PINE[Math.floor(r() * PINE.length)];
    B.add('cyl', 0, 1.1, 0, 1.1, 2.2, 1.1, TRUNK);
    [[6.4, 2.3, 1.8], [5.0, 2.1, 3.9], [3.6, 2.0, 5.8], [2.2, 1.7, 7.6]].forEach(function (t, i) {
      B.add('rbox', 0, t[2] + t[1] / 2, 0, t[0], t[1], t[0], i % 2 ? col : PINE[(i + 1) % 3]);
    });
  }
  function bush(B, x, y, z, k, r) {
    B.at(x, y, z, r() * 6.28, k);
    B.add('sph', 0, 1.0, 0, 3.2, 2.4, 3.0, LEAF[Math.floor(r() * 3)]);
    B.add('sph', 1.1, 0.8, 0.5, 2.0, 1.6, 2.0, LEAF[Math.floor(r() * 4)]);
  }
  function flowers(B, x, z, r, n, spread, y, big) {
    for (var i = 0; i < n; i++) {
      var fx = x + (r() - 0.5) * spread, fz = z + (r() - 0.5) * spread;
      var k = (big || 1) * (0.42 + r() * 0.3);
      B.at(fx, y || 0, fz, r() * 6.28, k);
      var h = 0.7 + r() * 0.7;
      B.add('cyl', 0, h / 2, 0, 0.09, h, 0.09, '#4f8f38');
      B.add('leaf', 0.14, h * 0.35, 0, 0.32, 0.5, 0.06, '#5a9a3e', { r: [0, 0, -0.7] });
      var col = FLOWER[Math.floor(r() * FLOWER.length)];
      if (r() < 0.55) {
        B.add('flower', 0, h + 0.02, 0, 0.72, 0.72, 0.1, col, { r: [-Math.PI / 2 + (r() - 0.5) * 0.5, 0, 0] });
        B.add('sph', 0, h + 0.07, 0, 0.22, 0.12, 0.22, '#f3cf4f');
      } else {
        B.add('petalcup', 0, h + 0.18, 0, 0.42, 0.46, 0.42, col);
      }
    }
  }
  function house(B, x, y, z, yaw, wall, roof, k) {
    B.at(x, y, z, yaw, k);
    B.box(0, 0, 0, 12.8, 0.6, 10.8, '#a3a7ad', { st: 1 });
    B.box(0, 0.6, 0, 12, 7, 10, wall);
    B.add('wedge', 0, 9.6, 2.75, 13.4, 4, 5.5, roof);
    B.add('wedge', 0, 9.6, -2.75, 13.4, 4, 5.5, roof, { r: [0, Math.PI, 0] });
    B.box(3.6, 9, -1.6, 1.6, 4, 1.6, '#9b5a43');
    B.box(0, 0.6, 5.05, 3.2, 5.6, 0.3, '#6b4226');
    [[-3.8, 5.02], [3.8, 5.02]].forEach(function (w) {
      B.box(w[0], 3.0, w[1], 3.0, 2.8, 0.3, WHITE);
      B.box(w[0], 3.3, w[1] + 0.08, 2.4, 2.2, 0.3, '#ffd98a', { m: 'neon', glow: 0.0 });
    });
  }
  function lighthouse(B, x, y, z, k) {
    B.at(x, y, z, 0, k);
    B.add('cyl', 0, 0.6, 0, 7.4, 1.2, 7.4, '#9da2a9', { st: 1 });
    var yy = 1.2;
    for (var i = 0; i < 5; i++) {
      var d = 5.2 - 1.4 * i / 5;
      B.add('cyl', 0, yy + 1.55, 0, d, 3.1, d, i % 2 ? WHITE : '#c4483c');
      yy += 3.1;
    }
    B.add('cyl', 0, yy + 0.25, 0, 5.4, 0.5, 5.4, '#34373d');
    B.add('cyl', 0, yy + 1.6, 0, 2.8, 2.6, 2.8, '#fff0b0', { m: 'neon' });
    B.add('cone', 0, yy + 3.8, 0, 3.6, 2.2, 3.6, '#c4483c');
  }
  function fence(B, x, z, yaw, len) {
    B.at(x, 0, z, yaw);
    var n = Math.max(2, Math.round(len / 2.2));
    for (var i = 0; i <= n; i++) B.box(-len / 2 + (i / n) * len, 0, 0, 0.42, 2.3, 0.42, WOOD);
    B.box(0, 0.8, 0, len, 0.3, 0.22, WOOD);
    B.box(0, 1.7, 0, len, 0.3, 0.22, WOOD);
  }

  function buildWorld(parts, r) {
    var B = new Builder(parts);
    // ---- the hilltop: a studded plate, grass top over dirt
    B.at(0, 0, 0, 0);
    B.box(0, -1.2, 10, 150, 1.2, 56, GRASS, { st: 1, m: 'grass' });
    B.box(0, -6, 10, 150, 4.8, 56, DIRT);
    // patches of a second green, a hair proud of the plate, studded too
    for (var i = 0; i < 26; i++) {
      var px = (r() - 0.5) * 120, pz = -16 + r() * 50;
      if (Math.abs(px) < 12 && pz > -6 && pz < 9) continue;
      var w = 2 + Math.floor(r() * 4) * 2, d = 2 + Math.floor(r() * 3) * 2;
      B.box(Math.round(px), 0, Math.round(pz), w, 0.18, d, r() < 0.5 ? GRASS2 : '#72ad50',
            { st: 1, m: 'grass' });
    }
    // ---- the slope away behind the crest, in steps
    B.box(0, -3.2, -26, 260, 2.0, 20, GRASS2, { st: 1, m: 'grass' });
    B.box(0, -7.0, -46, 320, 3.8, 22, GRASS_FAR, { m: 'grass' });
    // ---- the valley: meadow, lake, the town on the far shore
    B.box(0, -15, -330, 1400, 1, 560, '#86ad62', { m: 'grass' });
    B.box(60, -14.5, -300, 360, 0.6, 190, '#8fb3df', { m: 'glass' });
    // glints on the water under the sun
    for (var g = 0; g < 26; g++) {
      var gz = -230 - r() * 150, gx = 60 + (gz + 300) * -0.32 + (r() - 0.5) * 40;
      B.add('box', gx, -14.15, gz, 3 + r() * 9, 0.05, 0.5 + r() * 0.6, '#fff1c8',
            { m: 'neon', noShadow: 1 });
    }
    // rolling hills either side, with trees on them
    [[-150, -170, 70, 26, '#7fa95a'], [-80, -260, 90, 32, '#88ad5e'], [190, -210, 80, 22, '#86ab5e'],
     [-260, -330, 120, 44, '#8db060'], [300, -360, 130, 40, '#90b264'], [20, -420, 140, 30, '#93b46a']]
      .forEach(function (h) {
        B.at(0, 0, 0, 0);
        B.add('sph', h[0], -15, h[1], h[2] * 2, h[3] * 2, h[2] * 1.4, h[4], { m: 'grass' });
      });
    for (var t = 0; t < 70; t++) {
      var tx = (r() - 0.5) * 700, tz = -120 - r() * 300;
      if (tx > -20 && tx < 160 && tz < -210 && tz > -395) continue;   // the lake
      if (r() < 0.5) pine(B, tx, -15, tz, 1.6 + r() * 1.2, r);
      else ballTree(B, tx, -15, tz, 1.4 + r() * 1.0, r);
    }
    // the town and its lighthouse on the far shore
    var walls = ['#f2efe6', '#efe0c4', '#e9dccb', '#f3e4dc'];
    var roofs = ['#8E3560', '#3D4865', '#836D1C', '#5D4F19', '#a5483c'];
    for (var hI = 0; hI < 11; hI++) {
      var hx = -70 + hI * 13 + (r() - 0.5) * 6, hz = -400 - (r() * 26);
      house(B, hx, -15, hz, (r() - 0.5) * 0.6, walls[hI % 4], roofs[hI % 5], 0.9 + r() * 0.3);
    }
    lighthouse(B, 128, -15, -235, 1.25);
    // far mountains
    [[-500, -900, 260, 150], [-150, -1000, 300, 190], [250, -950, 280, 160], [620, -880, 240, 130],
     [80, -1100, 380, 230]].forEach(function (m, i) {
      B.at(0, 0, 0, 0);
      B.add('cone', m[0], -15 + m[3] / 2, m[1], m[2] * 2, m[3], m[2] * 1.6, ['#8c9cbf', '#9aa6c4', '#8d9ac0', '#a3abc8', '#93a0c2'][i]);
    });
    // ---- the floating island, the game's own haven, up in the sky
    B.at(-96, 118, -285, 0.4, 0.42);
    B.add('cyl', 0, 0, 0, 44, 3, 44, '#6fb24e', { st: 1 });
    B.add('cyl', 0, -1.4, 0, 47, 1.6, 47, '#e3cd8f');
    B.add('cyl', 0, -5.6, 0, 40, 7, 40, DIRT);
    B.add('cone', 0, -18, 0, 30, 18, 30, '#77797e', { r: [Math.PI, 0, 0] });
    B.add('box', 19, -12, 8, 3, 24, 1.2, '#cfeaff', { m: 'neon', a: 0.55, noShadow: 1 });
    house(B, -97.7, 118.6, -286.3, 0.5, '#f2efe6', '#c4483c', 0.34);
    ballTree(B, -92, 118.6, -282, 0.38, r, '#7cb34a');
    pine(B, -101.5, 118.6, -281.5, 0.34, r);
    // ---- the meadow round the friends
    ballTree(B, -21, 0, -14, 1.35, r, '#79ad45');
    ballTree(B, -27, 0, -8, 1.25, r, '#79ad45');
    ballTree(B, -41, 0, -2, 1.05, r, '#8fb546');
    ballTree(B, 36, 0, -14, 1.1, r, '#7eb04a');
    pine(B, 26, 0, -20, 1.2, r);
    pine(B, -34, 0, -20, 1.3, r);
    bush(B, -19, 0, -4, 1.2, r);
    bush(B, 21, 0, -6, 1.0, r);
    bush(B, -16, 0, 6, 0.9, r);
    fence(B, -18, -11, 0.12, 14);
    fence(B, 20, -12, -0.08, 16);
    // flowers all about, thickest where the camera will see them
    flowers(B, -12, 5, r, 30, 9);
    flowers(B, 12, 6, r, 30, 10);
    flowers(B, -20, 13, r, 26, 10);
    flowers(B, 19, 14, r, 26, 10);
    flowers(B, -4, 14, r, 14, 8);
    flowers(B, 6, 15, r, 14, 8);
    flowers(B, -30, -8, r, 30, 14);
    flowers(B, 30, -8, r, 30, 14);
    // close to the lens: soft shapes framing the bottom corners
    flowers(B, -12.5, 17.5, r, 16, 5, 0, 1.3);
    flowers(B, 13.5, 18, r, 16, 5, 0, 1.3);
  }

  /* Motes of light drifting in the warm air: pollen in the sunbeams. */
  function motes(parts, r) {
    for (var i = 0; i < 90; i++) {
      var x = (r() - 0.5) * 46, y = 0.8 + r() * 10, z = -10 + r() * 26;
      var near = z > 9;
      var s = near ? 0.10 + r() * 0.08 : 0.06 + r() * 0.06;
      parts.push({ t: 'sph', p: [x, y, z], s: [s, s, s],
                   c: r() < 0.15 ? C.cyan : (r() < 0.1 ? C.neon : '#ffe2a2'),
                   m: 'neon', noShadow: 1 });
    }
  }

  /* Confetti, thrown at the top of the jump and tumbling down through the
     golden air, and a few flower petals riding the breeze. */
  function confetti(parts, r, heads) {
    var start = parts.length;
    var tints = ['#ff4f86', '#ffd23a', '#3fd0ff', '#7dff6a', '#ffffff', '#b07cff', '#ff8a3d',
                 '#ff5c7a', '#ffe680'];
    for (var i = 0; i < 260; i++) {
      var x = (r() - 0.5) * 30, y = 2.5 + r() * 12.5, z = -3 + r() * 9;
      if (Math.abs(x) < 9 && y < 8.5 && z > -1.5 && z < 5) { if (r() < 0.7) continue; }
      var w = 0.16 + r() * 0.12;
      parts.push({ t: 'box', p: [x, y, z], s: [w, w * (0.55 + r() * 0.5), 0.02],
                   c: tints[Math.floor(r() * tints.length)],
                   r: [r() * 6.28, r() * 6.28, r() * 6.28], noShadow: 1, rim: 0 });
    }
    // a few ribbons of streamer, curling
    for (var k = 0; k < 9; k++) {
      var sx = (r() - 0.5) * 26, sy = 6 + r() * 7, sz = -1 + r() * 5;
      var col = tints[Math.floor(r() * tints.length)], ph = r() * 6.28;
      for (var j = 0; j < 9; j++) {
        parts.push({ t: 'box', p: [sx + Math.sin(ph + j * 0.8) * 0.35, sy - j * 0.22, sz + Math.cos(ph + j * 0.8) * 0.35],
                     s: [0.12, 0.26, 0.02], c: col, r: [0.3, ph + j * 0.8, 0.2], noShadow: 1 });
      }
    }
    for (var n = 0; n < 34; n++) {
      var nz = 11 + r() * 9, nx = (r() - 0.5) * (nz * 0.9), ny = 1.2 + r() * 9;
      if (Math.abs(nx) < nz * 0.25 && ny < 4.5) ny += 5.5;
      var nw = 0.22 + r() * 0.14;
      parts.push({ t: 'box', p: [nx, ny, nz], s: [nw, nw * 0.7, 0.025],
                   c: tints[Math.floor(r() * tints.length)],
                   r: [r() * 6.28, r() * 6.28, r() * 6.28], noShadow: 1 });
    }
    for (var f = 0; f < 40; f++) {
      parts.push({ t: 'flower', p: [(r() - 0.5) * 32, 1.5 + r() * 11, -4 + r() * 12],
                   s: [0.34, 0.34, 0.05], c: r() < 0.5 ? '#ffd6e8' : '#ffffff',
                   r: [r() * 6.28, r() * 6.28, r() * 6.28], noShadow: 1 });
    }
    // nothing lands on a face: drop any piece in front of one
    var eye = [0, 1.7, 25.5];
    var kept = parts.slice(start).filter(function (p) {
      return !(heads || []).some(function (h) {
        // distance from the head to the line of sight through the piece
        var d = sub(p.p, eye), e = sub(h, eye);
        var t = dot3(e, d) / dot3(d, d);
        if (t < 0.85) return false;
        var q = add(eye, scale(d, t));
        return Math.hypot(q[0] - h[0], q[1] - h[1], q[2] - h[2]) < h[3];
      });
    });
    parts.length = start;
    kept.forEach(function (p) { parts.push(p); });
  }

  /* The rest of the community, out on the meadow behind: a pair flying a
     kite, someone out walking with their pet, a couple of friends waving. */
  function community(parts, r) {
    var looks = [
      { body: 'female', skin: C.cyan, face: 'face_smile', hair: 'hair_ponytail', shirt: 'shirt_tee_red', pants: 'pants_jeans' },
      { body: 'male', skin: C.plum, face: 'face_grin', hair: 'hair_spikes', shirt: 'shirt_hoodie_blue', pants: 'pants_cargo' },
      { body: 'male', skin: C.gold, face: 'face_smile', hat: 'hat_bucket', shirt: 'shirt_hawaiian', pants: 'pants_shorts' },
      { body: 'female', skin: C.neon, face: 'face_wink', hair: 'hair_long', shirt: 'shirt_sp25_aran_jumper', pants: 'pants_jeans' },
      { body: 'male', skin: C.navy, face: 'face_grin', hair: 'hair_flattop', shirt: 'shirt_stripes', pants: 'pants_jl23_jorts' },
      { body: 'female', skin: C.taupe, face: 'face_smile', hair: 'hair_bob', shirt: 'shirt_hw26_harvest_flannel', pants: 'pants_cargo' }
    ];
    var spots = [
      { at: [-23.5, 0, -48], yaw: 0.5, armR: { target: [-25.5, 9.5, -47] }, look: 0 },
      { at: [-20.6, 0, -50], yaw: -0.3, armL: { target: [-18.3, 7.6, -49] }, look: 1 },
      { at: [-7.5, 0, -64], yaw: -0.6, look: 2, legs: [-0.45, 0.4] },
      { at: [19.5, 0, -58], yaw: 0.4, armL: { target: [22, 8.8, -57] }, look: 3 },
      { at: [-24, 0, -62], yaw: 0.2, armR: { target: [-26.5, 8.6, -61] }, look: 4 },
      { at: [28, 0, -66], yaw: -0.2, look: 5 }
    ];
    var heads = [];
    spots.forEach(function (s) {
      var L = looks[s.look], items = {};
      ['face', 'hair', 'hat', 'shirt', 'pants'].forEach(function (slot) { if (L[slot]) items[slot] = item(L[slot]); });
      var av = buildAvatar({ body: L.body, skin: L.skin, items: items, at: s.at, yaw: s.yaw,
                             armL: s.armL, armR: s.armR, legs: s.legs });
      av.forEach(function (p) { p.layer = 0; p.rim = 1; parts.push(p); });
    });
    // their pets
    var dog = buildPet({ species: 'fern', act: 'skip', t: 0.3, at: [-9.6, 0, -63], yaw: -0.8 });
    var hop = buildPet({ species: 'mochi', act: 'hop', t: 0.2, at: [30.2, 0, -64.5], yaw: -0.4 });
    dog.concat(hop).forEach(function (p) { p.layer = 0; p.rim = 1; parts.push(p); });
    // the pair's kite, high over the meadow
    var k = [-29, 22, -60];
    parts.push({ t: 'box', p: k, s: [2.2, 2.2, 0.1], c: '#2b8fd6', r: [0.1, 0.3, Math.PI / 4], noShadow: 1 });
    for (var i = 0; i < 6; i++) {
      parts.push({ t: 'box', p: [k[0] + Math.sin(i) * 0.4, k[1] - 1.6 - i * 0.7, k[2]], s: [0.4, 0.18, 0.05],
                   c: i % 2 ? '#ffd23a' : '#ff4f86', r: [0, 0, Math.PI / 4], noShadow: 1 });
    }
  }

  /* The picnic they jumped up from: a blanket, a basket, a cake, a ball. */
  function picnic(parts) {
    var B = new Builder(parts);
    B.at(-1.0, 0, 7.6, 0.12);
    B.add('box', 0, 0.05, 0, 6.2, 0.1, 3.6, '#c4385a', { dec: 'ea_gingham', dw: 1 });
    B.at(-3.4, 0, 7.4, 0.5, 0.8);
    B.box(0, 0.1, 0, 2.2, 1.3, 1.5, '#c9a46a', { dec: 'straw', dw: 1 });
    B.box(0, 1.4, 0, 2.3, 0.12, 1.6, '#e8dcc4');
    B.add('torus', 0, 1.55, 0, 1.6, 1.3, 0.22, '#a5824e');
    // a red rubber ball with a white band
    B.at(3.6, 0, 8.4, 0.4);
    B.add('sph', 0, 0.36, 0, 0.72, 0.72, 0.72, '#e33d4c');
    B.add('torus', 0, 0.36, 0, 0.74, 0.74, 0.16, '#ffffff', { r: [0.35, 0.6, 0.2] });
  }

  /* Butterflies tumbling about the friends, placed by where they fall in
     the frame -- in the gaps, never on a face. */
  var CAM = { eye: [0.0, 1.7, 25.5], target: [0.0, 4.75, 0.5], fov: 35.0, aspect: 16 / 9 };
  function onScreen(px, py, dist) {
    var f = norm(sub(CAM.target, CAM.eye));
    var rgt = norm([-f[2], 0, f[0]]);
    var up = [rgt[1] * f[2] - rgt[2] * f[1], rgt[2] * f[0] - rgt[0] * f[2], rgt[0] * f[1] - rgt[1] * f[0]];
    var t = Math.tan(CAM.fov * Math.PI / 360);
    var nx = (px / 1920 * 2 - 1) * t * CAM.aspect, ny = (1 - py / 1080 * 2) * t;
    var d = norm(add(add(f, scale(rgt, nx)), scale(up, ny)));
    return add(CAM.eye, scale(d, dist));
  }
  function butterflies(parts) {
    [[835, 600, 21.5, 0.5, '#ff8a2a'], [1505, 600, 20.5, -0.7, '#3fa9ff'],
     [560, 800, 17.5, 0.9, '#ffd23a'], [1150, 255, 25.5, -0.3, '#ff5ca8']].forEach(function (b) {
      var q = onScreen(b[0], b[1], b[2]);
      var x = q[0], y = q[1], z = q[2], yaw = b[3], col = b[4];
      [-1, 1].forEach(function (side) {
        parts.push({ t: 'leaf', p: [x + side * 0.22 * Math.cos(yaw), y + 0.06, z - side * 0.22 * Math.sin(yaw)],
                     s: [0.42, 0.5, 0.04], c: col, r: [0.25, yaw + side * 0.55, side * 0.9], noShadow: 1 });
        parts.push({ t: 'leaf', p: [x + side * 0.18 * Math.cos(yaw), y - 0.18, z - side * 0.18 * Math.sin(yaw)],
                     s: [0.3, 0.34, 0.04], c: col, r: [0.25, yaw + side * 0.55, side * 2.3], noShadow: 1 });
      });
      parts.push({ t: 'rbox', p: [x, y - 0.05, z], s: [0.07, 0.4, 0.07], c: '#2a2026', r: [0.25, yaw, 0], noShadow: 1 });
    });
  }

  /* A few birds in the sky, far off. */
  function birds(parts, r) {
    for (var i = 0; i < 9; i++) {
      var x = -46 + r() * 70, y = 27 + r() * 12, z = -95 - r() * 25;
      var sz = 2.2 + r() * 1.2, flap = 0.3 + r() * 0.45;
      parts.push({ t: 'box', p: [x - sz * 0.45, y, z], s: [sz, 0.22, 0.4], c: '#2e2a33',
                   r: [0, 0, flap], noShadow: 1 });
      parts.push({ t: 'box', p: [x + sz * 0.45, y, z], s: [sz, 0.22, 0.4], c: '#2e2a33',
                   r: [0, 0, -flap], noShadow: 1 });
    }
  }

  /* Rosa's kite: a diamond high on the right, its tail of little bows, and
     the line running down to her hand. */
  function kite(parts, hand) {
    var top = [15.5, 17.5, -14];
    parts.push({ t: 'box', p: top, s: [3.0, 3.0, 0.12], c: C.plum, r: [0.25, -0.35, Math.PI / 4] });
    parts.push({ t: 'box', p: add(top, [0, 0, 0.08]), s: [0.12, 4.2, 0.1], c: C.gold, r: [0.25, -0.35, 0] });
    parts.push({ t: 'box', p: add(top, [0, 0, 0.08]), s: [4.2, 0.12, 0.1], c: C.gold, r: [0.25, -0.35, 0] });
    var tail = [top[0] + 0.3, top[1] - 2.2, top[2]];
    for (var i = 0; i < 7; i++) {
      var p = [tail[0] - Math.sin(i * 0.9) * 0.6, tail[1] - i * 0.9, tail[2]];
      parts.push({ t: 'box', p: p, s: [0.04, 0.9, 0.04], c: '#e8dcc4', noShadow: 1 });
      parts.push({ t: 'box', p: [p[0], p[1] - 0.45, p[2]], s: [0.5, 0.22, 0.06],
                   c: i % 2 ? C.cyan : C.gold, r: [0, 0, Math.PI / 4], noShadow: 1 });
    }
    var bottom = [top[0] - 0.4, top[1] - 1.5, top[2] + 0.2];
    var d = sub(hand, bottom);
    var len = Math.hypot(d[0], d[1], d[2]);
    var n = 16, prev = bottom;
    for (var k = 1; k <= n; k++) {
      var t = k / n;
      var q = [bottom[0] + d[0] * t, bottom[1] + d[1] * t - Math.sin(Math.PI * t) * len * 0.035,
               bottom[2] + d[2] * t];
      var seg = sub(q, prev), sl = Math.hypot(seg[0], seg[1], seg[2]);
      parts.push({ t: 'box', p: scale(add(q, prev), 0.5), s: [0.035, 0.035, sl], c: '#f2ead8',
                   r: [-Math.asin(seg[1] / sl), Math.atan2(seg[0], seg[2]), 0], noShadow: 1 });
      prev = q;
    }
  }

  // ================================================================ the group
  function buildCast(parts, report) {
    var PI = petItems();
    var cast = {};
    function spec(key, extra) {
      var d = dressed(key);
      var o = { name: key, body: d.body, skin: d.skin, items: d.items };
      for (var k in extra) o[k] = extra[k];
      return o;
    }
    // ---------------------------------------------------- the back row, airborne
    // a chain of three in the middle, hands joined high
    var plum = spec('plum', { at: [-4.75, 2.15, -0.4], yaw: 0.12, lean: [-0.05, 0.08],
                              chest: [0.05, -0.06, 0.04], head: [0.1, 0.0, 0.12],
                              legs: [0.7, 0.95] });
    var cyan = spec('cyan', { at: [0.0, 2.75, -0.7], yaw: 0.0, lean: [-0.05, 0.0],
                              chest: [0.0, -0.05, 0.0], head: [0.0, 0.02, 0.06],
                              legs: [-0.7, 0.62] });
    var taupe = spec('taupe', { at: [4.8, 2.0, -0.4], yaw: -0.12, lean: [-0.04, -0.1],
                                chest: [-0.04, -0.04, -0.05], head: [-0.08, 0.0, -0.16],
                                legs: [0.85, 0.35] });
    joinHands(plum, 1, cyan, -1, 0.25);
    joinHands(cyan, 1, taupe, -1, 0.25);
    plum.armR = { target: [-7.6, 9.2, 0.4] };
    // the ends: star jumps flung wide
    var olive = spec('olive', { at: [-9.55, 1.45, 0.25], yaw: 0.3, lean: [0, 0.14],
                                head: [0.1, 0.02, 0.14],
                                stance: { legRoll: -0.38, legPinch: -0.25 },
                                armR: { target: [-12.6, 6.4, 1.6] }, armL: { target: [-8.7, 9.4, 1.5] } });
    var navy = spec('navy', { at: [9.6, 1.35, 0.25], yaw: -0.3, lean: [0, -0.12],
                              head: [-0.1, 0.0, -0.14], legs: [-0.55, 0.7],
                              armL: { target: [12.0, 8.2, 0.2] }, armR: { target: [7.7, 8.3, 1.0] } });
    // Taupe's free hand holds Luna's
    var lunaHand = [7.4, 6.9, 1.0];
    taupe.armL = { target: lunaHand };

    // ---------------------------------------------------- the front row
    // Gold throws Mochi up over his head -- she rises behind it, he grins at us
    var goldAt = [-6.55, 0, 3.55];
    var mochiAt = [goldAt[0] + 0.05, 4.35, goldAt[2] - 1.05];
    var gold = spec('gold', { at: goldAt, yaw: 0.2, lean: [-0.08, 0.02],
                              chest: [0.0, -0.06, 0.0], head: [0.06, -0.12, 0.06],
                              armR: { target: [mochiAt[0] - 0.42, mochiAt[1] + 1.25, mochiAt[2]] },
                              armL: { target: [mochiAt[0] + 0.42, mochiAt[1] + 1.25, mochiAt[2]] },
                              stance: { legPinch: -0.12 }, legs: [-0.1, 0.16] });
    // Neon sprints in toward the camera, one fist in the air, Ember in tow
    var neon = spec('neon', { at: [3.15, 0.5, 4.0], yaw: -0.18, lean: [0.12, 0.04],
                              chest: [0.08, 0.0, 0.0], head: [-0.1, 0.04, 0.12],
                              legs: [-0.85, 0.75],
                              armR: { target: [2.0, 2.6, 2.4] } });
    var emberHand = [5.7, 2.3, 5.1];
    neon.armL = { target: emberHand };

    [['plum', plum], ['cyan', cyan], ['taupe', taupe], ['olive', olive], ['navy', navy],
     ['gold', gold], ['neon', neon]].forEach(function (e) { cast[e[0]] = buildAvatar(e[1]); });

    // ---------------------------------------------------- the pets, all in motion
    // Mochi, thrown up to the sky behind Gold's head, arms wide, ears flying
    cast.mochi = buildPet({
      species: 'mochi', items: PI.mochi, act: 'cheer', t: 0.24,
      pose: { legL: 0.25, legR: -0.15, eyes: 'joy', mouth: 'open', blush: 1, earL: 1.25, earR: 1.0,
              skirt: 1.0, headPitch: 0.1, armLZ: 2.35, armRZ: 2.2, armL: -0.25, armR: -0.25 },
      at: mochiAt, yaw: 0.22, tilt: [0.05, -0.08]
    });
    // Pixel streaks in on her jets high on the left, reaching for her friends
    cast.pixel = buildPet({
      species: 'pixel', items: PI.pixel, act: 'run', t: 0.1,
      pose: { jet: 1, legL: 0.35, legR: 0.15, armL: -0.15, armLZ: 0.55, armR: -0.5, armRZ: 1.9,
              lean: 0.15, eyes: 'happy', mouth: 'grin', skirt: 0.8, swayX: 0.5, headPitch: 0.18,
              headRoll: -0.15, bob: 0 },
      hand: { side: 1, to: cast.olive.hand(1) }, yaw: 0.35, tilt: [0.12, -0.35]
    });
    // Luna twirls in the air, one hand in Taupe's
    cast.luna = buildPet({
      species: 'luna', items: PI.luna, act: 'twirl', t: 0.0,
      pose: { spin: -0.3, float: 0, armRZ: 1.45, armLZ: 1.25, armL: -0.3, skirt: 1.25,
              swayZ: 0.5, swayX: 0.3, eyes: 'joy', mouth: 'open', headRoll: 0.2, glow: 1 },
      hand: { side: -1, to: cast.taupe.hand(1) }, yaw: 0.15, tilt: [0.0, 0.22]
    });
    // Fern leaps up in front, one hand on her hat, skirt flying
    cast.fern = buildPet({
      species: 'fern', items: PI.fern, act: 'jump', t: 0.0,
      pose: { legL: -0.85, legR: 0.35, armLZ: 2.0, armRZ: 2.75, armR: -0.35, skirt: 1.2, perk: 1.3,
              eyes: 'joy', mouth: 'open', headPitch: -0.05, swayX: -0.4, blush: 0.6 },
      at: [-2.35, 2.85, 2.6], yaw: 0.15, tilt: [-0.05, 0.12]
    });
    // Ember bounds along beside Neon, hand in hers, tails ablaze
    cast.ember = buildPet({
      species: 'ember', items: PI.ember, act: 'jump', t: 0.0,
      pose: { flame: 1.6, legL: -0.9, legR: 0.55, armRZ: 2.55, armR: -0.2, armLZ: 1.3,
              skirt: 0.9, eyes: 'joy', mouth: 'grin', swayX: 0.5, headRoll: -0.12 },
      hand: { side: -1, to: cast.neon.hand(1) }, yaw: -0.4, tilt: [0.1, -0.08]
    });

    Object.keys(cast).forEach(function (k) { cast[k].forEach(function (p) { parts.push(p); }); });
    // Pixel's jet trail, curling back the way she came
    var pa = cast.pixel.at;
    for (var i = 0; i < 46; i++) {
      var t = i / 45;
      var q = [pa[0] - 0.2 - t * 3.6 - Math.sin(t * 2.4) * 0.5, pa[1] - 0.15 + t * 1.6 + t * t * 1.4,
               pa[2] - 0.4 - t * 1.2];
      var sz = 0.3 * (1 - t * 0.7);
      parts.push({ t: 'sph', p: q, s: [sz, sz, sz], c: i % 4 ? '#4ff2ff' : '#e8feff', m: 'neon',
                   a: 0.8 - t * 0.62, noShadow: 1 });
    }
    // sparks off Ember's tails
    var ea = cast.ember.at;
    for (var k = 0; k < 14; k++) {
      var ang = k * 2.39996, rad = 0.9 + (k % 5) * 0.22;
      parts.push({ t: 'sph', p: [ea[0] + Math.cos(ang) * rad, ea[1] + 2.05 + Math.sin(ang) * rad * 0.7, ea[2] - 0.2],
                   s: [0.09, 0.09, 0.09], c: k % 2 ? '#ffc23a' : '#ff7a2a', m: 'neon', noShadow: 1 });
    }
    cast.kiteHand = cast.navy.hand(1);
    cast.heads = [];
    ['plum', 'cyan', 'taupe', 'olive', 'navy', 'gold', 'neon'].forEach(function (k) {
      var t = cast[k].headTop; cast.heads.push([t[0], t[1] - 0.6, t[2], 1.45]);
    });
    ['mochi', 'pixel', 'luna', 'fern', 'ember'].forEach(function (k) {
      var a = cast[k].at; cast.heads.push([a[0], a[1] + 1.95, a[2], 1.1]);
    });
    return cast;
  }

  // ================================================================ lights
  var L = Studio.hexLinear;
  function sky() {
    return {
      top: L('#3766c8'), mid: L('#86aee4'), horizon: L('#ffc888'), glow: L('#ff9038'),
      sunDir: [0.418, 0.30, -0.857], sunColor: [7.0, 4.6, 2.5], clouds: 0.9,
      cloudLit: L('#ffe9c4'), cloudShade: L('#c9a7b8')
    };
  }
  function skyColour(s) {
    var sd = norm(s.sunDir);
    return function (d) {
      var h = Math.max(0, d[1]);
      var t1 = smooth(0, 0.22, h), t2 = smooth(0.18, 0.85, h);
      var c = [0, 1, 2].map(function (k) {
        var a = s.horizon[k] + (s.mid[k] - s.horizon[k]) * t1;
        return a + (s.top[k] - a) * t2;
      });
      var cs = Math.max(0, d[0] * sd[0] + d[1] * sd[1] + d[2] * sd[2]);
      var band = Math.exp(-h * 7);
      var glow = (Math.pow(cs, 6) * 0.26 + Math.pow(cs, 70) * 0.38) * (0.6 + 0.4 * band);
      return c.map(function (v, k) { return v + s.glow[k] * glow; });
    };
  }
  function smooth(a, b, x) { var t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }

  // ================================================================ render
  function hiresAtlas(k) {
    var CELL = Textures.CELL, GRID = Textures.GRID;
    var canvas = document.createElement('canvas');
    canvas.width = CELL * GRID * k;
    canvas.height = CELL * GRID * k;
    var ctx = canvas.getContext('2d', { willReadFrequently: true });
    ctx.setTransform(k, 0, 0, k, 0, 0);
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, CELL, CELL);
    Textures.atlasCanvas = canvas;
    Textures.ctx = ctx;
  }

  global.renderScene = function (opts) {
    var lines = [];
    function say(m) { lines.push(m); console.log(m); }
    var atlasK = opts.preview ? 2 : 4;
    hiresAtlas(atlasK);
    var parts = [];
    var r = mulberry(20261214);
    buildWorld(parts, r);
    var cast = opts.debug === 'lookbook' ? lookbook(parts) : buildCast(parts, say);
    if (opts.debug !== 'lookbook') {
      motes(parts, r);
      birds(parts, r);
      kite(parts, cast.kiteHand);
      confetti(parts, r, cast.heads);
      community(parts, r);
      picnic(parts);
      butterflies(parts);
    }
    // paint every decal the parts ask for, then hold the characters to the palette
    parts.forEach(function (p) { if (p.dec && !p.decSlot) p.decSlot = Textures.decal(p.dec); });

    var studio = new Studio({ width: opts.width, height: opts.height,
                              supersample: opts.supersample, log: say });
    studio.prepareMeshes();
    studio.setParts(parts);
    studio.uploadAtlas();
    var s = sky();
    var q = opts.quality;
    var keyDir = [-0.52, 0.56, 0.64];
    var lights = Studio.lightRig({
      seed: 11,
      sun: { dir: s.sunDir, spread: 0.035, samples: Math.max(6, Math.round(28 * q)),
             radiance: [3.1, 2.0, 1.12], wrap: 0.0 },
      key: { dir: keyDir, spread: 0.32, samples: Math.max(6, Math.round(24 * q)),
             radiance: [1.0, 0.9, 0.8], far: true, world: 0.35 },
      sky: { samples: Math.max(24, Math.round(150 * q)), intensity: 0.75, color: skyColour(s),
             far: true }
    });
    say('lights: ' + lights.length);
    var cam = { eye: [0.0, 1.7, 25.5], target: [0.0, 4.75, 0.5], fov: 35.0 };
    if (opts.debug === 'lookbook') cam = { eye: [1.5, 4.2, 24], target: [0.5, 2.6, 2], fov: 33 };
    studio.render({
      camera: cam,
      shadow: { nearRes: opts.preview ? 2048 : 4096, farRes: opts.preview ? 1024 : 2048,
                near: { centre: [0, 4, 1.5], radius: 16, depth: 60 },
                far: { centre: [0, 0, -40], radius: 120, depth: 260 } },
      lights: lights,
      sky: s,
      bounce: [0.11, 0.12, 0.05],
      rim: { color: [2.2, 1.45, 0.75], dir: s.sunDir, strength: 0.75 },
      fog: { color: L('#f5d3ae'), start: 60, end: 700, max: 0.78 },
      key: { dir: keyDir, color: [0.95, 0.86, 0.78] },
      ambient: [0.35, 0.33, 0.36],
      neon: 2.2,
      dof: { focus: 24.5, aperture: 9, maxCoc: 11, nearKeep: 0.9 },
      bloom: { threshold: 1.05, strength: 0.32 },
      shafts: { strength: 0.26, threshold: 1.0, density: 0.85, decay: 0.972, color: [1.0, 0.74, 0.42] },
      grade: { exposure: 1.0, vignette: 0.32, grain: 0.010, saturation: 1.08, contrast: 1.07,
               lift: [0.018, 0.010, 0.0], gain: [1.0, 0.985, 0.96] }
    });
    var c2 = document.createElement('canvas');
    c2.width = opts.width; c2.height = opts.height;
    c2.getContext('2d').drawImage(studio.canvas, 0, 0);
    return { png: c2.toDataURL('image/png'), width: opts.width, height: opts.height,
             report: lines.join('\n') };
  };
})(window);
