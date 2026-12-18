/* Blockhaven key art: "Pet Day in Haven Square".

   Pet Day in the town square: a balloon arch over the far side, bunting
   from lamp post to lamp post, the café and the ice-cream parlour busy, the
   whole town out with their pets -- and six friends and their pets caught at
   the top of the moment as the camera finds them:

     * Lily up on the bench, arms flung up, Mochi riding on her head and
       cheering with her, heart-eyed
     * Leo leaping, his confetti popper going off over everybody's heads,
       slapping a mid-air high five with Ember
     * Nova spinning with her glow sticks, neon wings blazing, rings of light
       round her and Pixel looping through them on her jet boots
     * Ivy kneeling on the paving with Luna squeezed cheek to cheek
     * Kai running in late, Fern pulling him along by the hand
     * Max lounging in front like a cover model, Oreo -- his tuxedo bunny --
       sitting up on his hip and waving

   Every character is the game's own -- Avatar.build() and Pet.build() from
   static/js/engine -- wearing real catalogue items in their own colours
   (the boldest the shop has: neon wings, ice wings, an aurora ombre, a laser
   mohawk, a ringmaster's topper...), every player with the same skin,
   #ffdd45.  The pets wear real pet wardrobe items, Oreo in her owner's black
   and white.  What they hold are real catalogue items too: the confetti
   cannon and the glow sticks.  The square is built from the haven's own
   props (static/js/family/haven.js) and the game's studded plastic, the way
   a film set is built: only what the camera sees, but all of that.

   The rig is the game's rig; what this file adds is posing on top of it: a
   head that turns to find the camera and stays upright doing it (whatever
   the body is doing -- leaping, kneeling, lying along the paving), a chest
   that bends at the waist, a whole body that leans, tips over and leaves
   the ground, arms aimed at points in the world through the rig's own swing
   and roll, held items carried by any arm at any angle, and pets placed by
   their own bones -- on a head, in a hug, a hand to a hand. */
(function (global) {
  'use strict';

  // ================================================================ the shot
  /* The camera everybody looks at: a friend crouched at the edge of the
     square, the lens low so the jumps look high and the sky stays behind
     the heads.  The frame is shifted up rather than tilted, so the
     buildings stay upright. */
  var CAM = { eye: [0.6, 3.6, 20.5], target: [0.6, 3.6, 0], fov: 38, shiftY: 0.22 };
  // every player's skin, the same for all of them
  var SKIN = '#ffdd45';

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
  function lerp3(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }
  function dot3(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  /* yaw, then pitch, then roll -- the renderer's own order */
  function rot(y, x, z) { return eulerMatrix([x || 0, y || 0, z || 0]); }
  /* A turn of ``angle`` about ``axis``. */
  function axisAngle(axis, angle) {
    var a = norm(axis), c = Math.cos(angle), s = Math.sin(angle), t = 1 - c;
    var x = a[0], y = a[1], z = a[2];
    return [t * x * x + c, t * x * y + s * z, t * x * z - s * y,
            t * x * y - s * z, t * y * y + c, t * y * z + s * x,
            t * x * z + s * y, t * y * z - s * x, t * z * z + c];
  }

  /* A head's turn in the world: facing ``dir``, its own up as near ``up``
     (the world's, unless told otherwise) as it can be, then tipped by
     ``roll`` -- so a head finds the camera the same way on a body that is
     standing, sitting, leaping or lying on the paving. */
  function facing(dir, roll, up) {
    var f = norm(dir);
    var left = cross(up ? norm(up) : [0, 1, 0], f);
    if (Math.hypot(left[0], left[1], left[2]) < 1e-4) left = cross([0, 0, 1], f);
    left = norm(left);
    var u = cross(f, left);
    var m = [left[0], left[1], left[2], u[0], u[1], u[2], f[0], f[1], f[2]];
    return roll ? mul(m, eulerMatrix([0, 0, roll])) : m;
  }
  /* ...but turned no further than ``limit`` from ``ref`` (where the body faces). */
  function within(dir, ref, limit) {
    var f = norm(dir), c = clamp(dot3(f, ref), -1, 1);
    if (Math.acos(c) <= limit) return f;
    var perp = norm(sub(f, scale(ref, c)));
    return add(scale(ref, Math.cos(limit)), scale(perp, Math.sin(limit)));
  }

  /* Turn parts by ``m`` about ``pivot`` (and then move them by ``move``). */
  function turn(parts, m, pivot, move) {
    move = move || [0, 0, 0];
    parts.forEach(function (p) {
      var d = apply(m, sub(p.p, pivot));
      p.p = add(add(pivot, d), move);
      p.r = matrixEuler(mul(m, eulerMatrix(p.r || [0, 0, 0])));
    });
  }

  // ================================================================ players
  /* A player is described by a spec:
       body      'male' | 'female'
       items     {face, hair, hat, shirt, pants, belt, back}
       at        [x, y, z] of the feet before any lean
       yaw       turn of the whole body
       lean      [forward, sideways] of the whole body about the feet
       tip       a whole-body turn on top of that, as a matrix (a cartwheel)
       chest     [yaw, pitch, roll] bend at the waist
       head      [yaw, pitch, roll] on the neck -- added to the look
       look      a point to turn the face toward (the camera)
       lookLimit how far the head turns from where the chest faces (radians)
       lookUp    0..1: how far the head's up follows the body's rather than
                 the world's (a cartwheeling head stays mostly with its body)
       stance    extra pose fields (hipShift, hipRoll, legPinch, legRoll ...)
       legs      [left swing, right swing]  (negative: forward)
       sit       legs out in front, flat
       armL/armR {target:[x,y,z]} in the world, or {swing, roll}
       hold      {id, side, turn, along} a catalogue item in a hand          */
  function basePose(spec) {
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
    return pose;
  }

  /* Where a player's body is: the transforms buildAvatar will use, worked
     out before it builds -- including where the head turns to find the
     camera -- so friends' hands, pets in arms and riders on backs can all be
     placed against it. */
  function avatarFrame(spec) {
    var body = Avatar.body(spec.body);
    var at = spec.at || [0, 0, 0];
    var lean = spec.lean || [0, 0];
    var Rb = mul(rot(spec.yaw || 0), rot(0, lean[0], lean[1]));
    if (spec.tip) Rb = mul(spec.tip, Rb);
    var ch = (spec.chest || [0, 0, 0]).slice();
    var hd = spec.head || [0, 0, 0];
    var waist = [0, body.waistLine, 0];
    var neck = [0, body.head.neck.y + body.head.neck.size[1] / 2, 0];
    var Rc = rot(ch[0], ch[1], ch[2]);
    function headPlace(Rcx) {
      var Rbc = mul(Rb, Rcx);
      var neckW = add(at, apply(Rb, add(waist, apply(Rcx, sub(neck, waist)))));
      return { Rbc: Rbc, centre: add(neckW, apply(Rbc, [0, 0.62, 0.1])), fwd: apply(Rbc, [0, 0, 1]) };
    }
    var Rh = rot(hd[0], hd[1], hd[2]);
    if (spec.look) {
      var limit = spec.lookLimit || 1.05;
      var hp = headPlace(Rc);
      if (!spec.noChestHelp && !spec.tip) {
        // past what the neck can do, the chest turns about the body's own up
        var fl = apply(transpose(hp.Rbc), sub(spec.look, hp.centre));
        var yaw = Math.atan2(fl[0], fl[2]);
        if (Math.abs(yaw) > limit) {
          ch[0] += clamp(yaw - (yaw > 0 ? limit : -limit), -0.75, 0.75);
          Rc = rot(ch[0], ch[1], ch[2]);
          hp = headPlace(Rc);
        }
      }
      var f = within(sub(spec.look, hp.centre), hp.fwd, limit);
      var up = lerp3([0, 1, 0], apply(hp.Rbc, [0, 1, 0]), spec.lookUp || 0);
      var Rw = mul(facing(f, hd[2], up), rot(hd[0], hd[1], 0));
      Rh = mul(transpose(hp.Rbc), Rw);
    }
    function upperWorld(p) { return add(at, apply(Rb, add(waist, apply(Rc, sub(p, waist))))); }
    function lowerWorld(p) { return add(at, apply(Rb, p)); }
    return {
      body: body, at: at, Rb: Rb, Rc: Rc, Rh: Rh, waist: waist, neck: neck,
      upperWorld: upperWorld, lowerWorld: lowerWorld, Rbc: mul(Rb, Rc), RbcT: transpose(mul(Rb, Rc)),
      shoulder: function (side) { return upperWorld([side * body.arm.x, body.arm.pivotY, 0]); },
      headCentre: function () {
        return upperWorld(add(neck, apply(Rh, [0, body.head.centre[1] - neck[1], 0])));
      },
      headTop: function () {
        return upperWorld(add(neck, apply(Rh, [0, body.head.centre[1] - neck[1] + body.head.size[1] * 0.5, 0])));
      },
      armLength: body.arm.size[1]
    };
  }

  /* An arm's swing and roll (the rig's own, in the chest's frame) that
     point it from its shoulder at a world point. */
  function aimArm(F, side, target) {
    var d = apply(F.RbcT, norm(sub(target, F.shoulder(side))));
    return { swing: Math.atan2(-d[2], -d[1]), roll: Math.asin(clamp(d[0], -1, 1)) };
  }

  function buildAvatar(spec) {
    var desc = {
      body_type: spec.body,
      colors: { head: SKIN, left_arm: SKIN, right_arm: SKIN, torso: SKIN, hips: SKIN,
                left_leg: SKIN, right_leg: SKIN },
      items: spec.items || {}
    };
    var body = Avatar.body(desc);
    var F = avatarFrame(spec);
    var pose = basePose(spec);
    function aim(side, a) {
      if (!a) return;
      var sr = a.target ? aimArm(F, side, a.target) : { swing: a.swing || 0, roll: a.roll || 0 };
      if (side < 0) { pose.armR = sr.swing; pose.armRZ = sr.roll; }
      else { pose.armL = sr.swing; pose.armLZ = sr.roll; }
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
    var hat = desc.items.hat;
    var hatN = hat && hat.data && hat.data.parts ? hat.data.parts.length : 0;
    var headSet = [], upperSet = [];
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
    turn(headSet, F.Rh, F.neck);
    turn(upperSet, F.Rc, F.waist);
    turn(parts, F.Rb, [0, 0, 0], F.at);
    // the arm's own frame, in the world: the chest's, then the rig's swing
    // about x and roll about z
    function armFrame(side) {
      var sw = side < 0 ? pose.armR : pose.armL, rl = side < 0 ? pose.armRZ : pose.armLZ;
      return mul(F.Rbc, mul(rot(0, sw, 0), rot(0, 0, rl)));
    }
    function hand(side, along) {
      var len = body.arm.size[1] * (along === undefined ? 1 : along);
      return add(F.shoulder(side), apply(armFrame(side), [0, -len, 0]));
    }
    // a held item: the rig's own grip (the item's +y out of the fist, the way
    // the game holds it with the arm hanging), carried round by the arm
    var G = null, base = null;
    if (spec.hold) {
      var it = ITEMS[spec.hold.id];
      var side = spec.hold.side || -1;
      if (it && it.data && it.data.parts) {
        G = mul(armFrame(side), mul(rot(0, Math.PI / 2, 0), spec.hold.turn || rot(0)));
        base = hand(side, spec.hold.along === undefined ? 0.98 : spec.hold.along);
        it.data.parts.forEach(function (piece) {
          var q = { t: piece.t || 'box', p: add(base, apply(G, piece.p)), s: piece.s.slice(), c: piece.c,
                    r: matrixEuler(mul(G, eulerMatrix(piece.r || [0, 0, 0]))), layer: 1 };
          if (piece.m) q.m = piece.m;
          if (piece.a !== undefined) q.a = piece.a;
          if (piece.decal) q.dec = piece.decal;
          if (piece.dw) q.dw = piece.dw;
          parts.push(q);
        });
      }
    }
    parts.name = spec.name;
    parts.frame = F;
    parts.pose = pose;
    if (spec.hold) parts.grip = { G: G, base: base };
    // where the hands ended up, for anything that wants to hold on
    parts.hand = hand;
    parts.headCentre = F.headCentre();
    return parts;
  }

  // ================================================================ pets
  var PB = Pet.B;
  /* A pet's pose: the named action at its moment, then the overrides. */
  function petPose(spec) {
    var pose = Pet.act(spec.act || 'idle', spec.t || 0.5);
    var sp = Pet.species({ species: spec.species });
    if (sp.eyes && pose.eyes === 'open') pose.eyes = sp.eyes;
    if (sp.mouth && pose.mouth === 'smile') pose.mouth = sp.mouth;
    if (spec.pose) Object.keys(spec.pose).forEach(function (k) { pose[k] = spec.pose[k]; });
    return pose;
  }
  /* Her bones, in her own frame -- the same chain Pet.build() hangs her
     from: root, hips, torso, then a shoulder and a hand, a hip and a foot. */
  function petBones(pose) {
    function child(parent, offset, r) {
      var o = apply(parent.m, offset);
      var m = (r && (r[0] || r[1] || r[2])) ? mul(parent.m, eulerMatrix(r)) : parent.m;
      return { t: add(parent.t, o), m: m };
    }
    var sit = clamp(pose.sit || 0, 0, 1), lie = clamp(pose.lie || 0, 0, 1);
    var lift = (pose.bob || 0) + (pose.float || 0) - sit * (PB.pelvisY - 0.30);
    var root = { t: [0, 0, 0], m: eulerMatrix([0, pose.spin || 0, 0]) };
    var hips = child(root, [0, PB.pelvisY + lift - lie * 0.46, lie * 0.5],
                     [(pose.lean || 0) * 0.35 + lie * Math.PI * 0.5, pose.hipTwist || 0,
                      (pose.roll || 0) * 0.4]);
    var torso = child(hips, [0, PB.waistY - PB.pelvisY, 0],
                      [(pose.lean || 0) * 0.65, pose.twist || 0, (pose.roll || 0) * 0.6]);
    return {
      hips: hips, torso: torso,
      hand: function (side) {
        var a1 = side < 0 ? pose.armR : pose.armL, a2 = side < 0 ? pose.armRZ : pose.armLZ;
        var arm = child(torso, [side * PB.armX, PB.shoulderY - PB.waistY, 0],
                        [a1 || 0, 0, side * (PB.armRest + (a2 || 0))]);
        return child(arm, [0, -PB.arm[1] - 0.02, 0], null).t;
      },
      neck: function () { return child(torso, [0, PB.neckY - PB.waistY, 0], null); }
    };
  }
  /* Build one pet.  spec: species, items, colors, act, t, pose overrides,
     at, yaw, tilt [pitch, roll] or R (a matrix); hand: {side, to} to put her
     hand there instead of placing her by ``at``; waist: a point to put her
     waist at (held up by it); look: a point to turn her face toward. */
  function petPlacement(spec) {
    var pose = petPose(spec);
    var tilt = spec.tilt || [0, 0];
    var R = spec.R || mul(rot(spec.yaw || 0), rot(0, tilt[0], tilt[1]));
    var bones = petBones(pose);
    var at = spec.at || [0, 0, 0];
    if (spec.hand) at = sub(spec.hand.to, apply(R, bones.hand(spec.hand.side)));
    if (spec.waist) at = sub(spec.waist, apply(R, bones.torso.t));
    var neck = bones.neck();
    var M = mul(R, neck.m);
    var neckW = add(at, apply(R, neck.t));
    if (spec.look) {
      var headC = add(neckW, apply(M, [0, PB.headUp, 0.05]));
      var f = within(sub(spec.look, headC), apply(M, [0, 0, 1]), spec.lookLimit || 1.15);
      var up = lerp3([0, 1, 0], apply(M, [0, 1, 0]), spec.lookUp || 0);
      var e = matrixEuler(mul(transpose(M), facing(f, spec.headRoll || 0, up)));
      pose.headPitch = e[0]; pose.headYaw = e[1]; pose.headRoll = e[2];
    }
    var headR = mul(M, eulerMatrix([pose.headPitch || 0, pose.headYaw || 0, pose.headRoll || 0]));
    return { pose: pose, R: R, at: at, bones: bones,
             headCentre: add(neckW, apply(headR, [0, PB.headUp, 0])), headR: headR };
  }
  function buildPet(spec) {
    var pet = { species: spec.species, items: spec.items || {}, tags: [] };
    if (spec.colors) pet.colors = spec.colors;
    var pl = petPlacement(spec);
    var parts = Pet.build(pet, { position: [0, 0, 0], yaw: 0, pose: pl.pose, time: spec.t || 0.5 });
    turn(parts, pl.R, [0, 0, 0], pl.at);
    parts.forEach(function (p) { p.layer = 1; });
    parts.at = pl.at;
    parts.R = pl.R;
    parts.headCentre = pl.headCentre;
    parts.hand = function (side) { return add(pl.at, apply(pl.R, pl.bones.hand(side))); };
    parts.waist = add(pl.at, apply(pl.R, pl.bones.torso.t));
    return parts;
  }

  // ================================================================ the cast
  /* Six friends, six looks, every piece a real catalogue item in its own
     colours -- each look built round one colour family, so nobody blends
     into the person beside them, and each with a silhouette of its own
     (wings, a top hat, a mohawk of light, balloons) so they read at a
     glance.  Everybody's skin is the same #ffdd45. */
  var LOOKS = {
    // the rainbow fairy: white knit and lilac, a tiara, butterfly wings
    lily: { body: 'female', face: 'face_sp23_rainbow_blush', hair: 'hair_ea22_bobbed_bow',
            hat: 'hat_ny23_glitter_tiara', shirt: 'shirt_sp23_rainbow_jumper',
            pants: 'pants_ea22_zigzag_dungarees', back: 'back_ea22_butterfly_wings' },
    // the showman: scarlet tailcoat, white breeches, the champion's belt, a cape
    leo:  { body: 'male', face: 'face_ea22_egg_cited', hair: 'hair_hw25_strongman_handlebar',
            hat: 'hat_hw25_ringmaster_topper', shirt: 'shirt_hw25_ringmaster_coat',
            pants: 'pants_ea26_court_breeches', belt: 'belt_champion', back: 'back_cape' },
    // the raver: midnight purple and neon, a mohawk of light, neon wings
    nova: { body: 'female', face: 'face_ny25_pixel_smile', hat: 'hat_ny25_laser_mohawk',
            shirt: 'shirt_ny25_synth_jacket', pants: 'pants_ny25_glow_leggings',
            belt: 'belt_neon', back: 'back_ny25_neon_wings' },
    // the aurora: silver sequins, starlit navy, the northern lights for hair, ice wings
    ivy:  { body: 'female', face: 'face_sp22_lucky_wink', hair: 'hair_xm26_aurora_ombre',
            hat: 'hat_ny26_starlight_wreath', shirt: 'shirt_ny26_silver_sequin',
            pants: 'pants_ny22_starlit_slacks', back: 'back_xm26_ice_wings' },
    // the festival kid: island shirt, jorts, balloons tied to his head
    kai:  { body: 'male', face: 'face_jl24_starry_eyed', hair: 'hair_quiff',
            hat: 'hat_hw25_runaway_balloons', shirt: 'shirt_hawaiian', pants: 'pants_jl23_jorts' },
    // the DJ: a blaze-orange parka, cassette headphones, a keytar slung on his back
    max:  { body: 'male', face: 'face_cool', hair: 'hair_ny22_midnight_slick',
            hat: 'hat_ny25_cassette_phones', shirt: 'shirt_xm26_expedition_parka',
            pants: 'pants_ny24_blast_trousers', back: 'back_ny25_keytar' }
  };
  /* Second thoughts, for the lookbook only. */
  var ALTS = {
    lily: { body: 'female', face: 'face_xm26_starry_eyed', hair: 'hair_ea22_pastel_pigtails',
            hat: 'hat_hw25_cotton_candy', shirt: 'shirt_sp23_rainbow_jumper',
            pants: 'pants_ea22_zigzag_dungarees', back: 'back_ea22_butterfly_wings' },
    leo:  { body: 'male', face: 'face_ny26_countdown_cheer', hair: 'hair_jl23_pompadour',
            hat: 'hat_ny22_midnight_topper', shirt: 'shirt_hw25_ringmaster_coat',
            pants: 'pants_tux', belt: 'belt_champion', back: 'back_sp23_rainbow_cape' },
    nova: { body: 'female', face: 'face_ny25_pixel_smile', hair: 'hair_ny25_neon_sideshave',
            hat: 'hat_ny25_synth_visor', shirt: 'shirt_ny25_synth_jacket',
            pants: 'pants_neon', belt: 'belt_neon', back: 'back_ny25_keytar' },
    ivy:  { body: 'female', face: 'face_xm26_starry_eyed', hair: 'hair_xm26_aurora_ombre',
            hat: 'hat_xm26_aurora_crown', shirt: 'shirt_ny26_silver_sequin',
            pants: 'pants_xm22_snow_pants', back: 'back_xm26_aurora_cape' },
    kai:  { body: 'male', face: 'face_ea22_egg_cited', hair: 'hair_sp23_sunbreak_spikes',
            hat: 'hat_sp23_rainbow_crown', shirt: 'shirt_sp26_loud_jacket',
            pants: 'pants_jl22_star_shorts', back: 'back_jetpack' },
    max:  { body: 'male', face: 'face_ny23_starlet', hair: 'hair_ny25_retro_perm',
            hat: 'hat_ny23_sequin_fedora', shirt: 'shirt_tux',
            pants: 'pants_ny22_starlit_slacks', back: 'back_ny26_streamer_cape' }
  };
  /* What each of them carries: real catalogue items, held in the hand. */
  var HOLDS = { leo: 'use_ny22_confetti_cannon', nova: 'use_ny25_glowstick',
                kai: 'use_hw25_balloon_animals', max: 'use_ny22_noisemaker' };

  function dressed(key, alt) {
    var o = (alt ? ALTS : LOOKS)[key], items = {};
    ['face', 'hair', 'hat', 'shirt', 'pants', 'belt', 'back'].forEach(function (slot) {
      if (o[slot]) items[slot] = item(o[slot]);
    });
    // bare legs below a pair of shorts are the player's own skin
    if (items.pants && items.pants.data && items.pants.data.skin) items.pants.data.skin = SKIN;
    return { body: o.body, items: items };
  }

  /* The pets: each in her own species' colours (Oreo is a Mochi in her
     owner's black and white) and her own real wardrobe items. */
  function petLooks() {
    function set(list) {
      var o = {};
      list.forEach(function (id) { var it = item(id); if (it) o[it.slot.replace('pet_', '')] = it; });
      return o;
    }
    return {
      mochi: { species: 'mochi', items: set(['pet_back_wings', 'pet_neck_ruff', 'pet_face_stickers']) },
      ember: { species: 'ember', items: set(['pet_back_cape', 'pet_top_jersey', 'pet_face_plaster']) },
      pixel: { species: 'pixel', items: set(['pet_back_jetpack', 'pet_face_stars']) },
      luna:  { species: 'luna', items: set(['pet_hat_witch', 'pet_top_starry', 'pet_pin_moon']) },
      fern:  { species: 'fern', items: set(['pet_hat_frog', 'pet_top_overalls', 'pet_neck_scarf']) },
      oreo:  { species: 'mochi', items: set(['pet_neck_bowtie', 'pet_face_monocle', 'pet_hat_crown']),
               colors: { hair: '#2b2a33', outfit: '#f7f5f2', accent: '#1d1c22', eyes: '#3d7cff',
                         legs: '#1d1c22' } }
    };
  }

  /* A lineup, for choosing: the six looks in front, the second thoughts
     behind, and the pets at their feet. */
  function lookbook(parts) {
    var keys = Object.keys(LOOKS);
    keys.forEach(function (k, i) {
      var d = dressed(k);
      buildAvatar({ body: d.body, items: d.items, at: [-10.5 + i * 4.2, 0, 2], yaw: 0.3,
                    hold: HOLDS[k] ? { id: HOLDS[k], side: -1 } : null,
                    armR: HOLDS[k] ? { swing: -0.6, roll: -0.1 } : null })
        .forEach(function (p) { parts.push(p); });
      var a = dressed(k, true);
      buildAvatar({ body: a.body, items: a.items, at: [-10.5 + i * 4.2, 0, -5], yaw: 0.3 })
        .forEach(function (p) { parts.push(p); });
    });
    var P = petLooks();
    Object.keys(P).forEach(function (k, i) {
      var s = P[k];
      buildPet({ species: s.species, items: s.items, colors: s.colors, act: 'idle',
                 at: [-10.5 + i * 4.2 + 1.6, 0, 4.2], yaw: 0.3 })
        .forEach(function (p) { parts.push(p); });
    });
    return {};
  }

  // ================================================================ the set
  /* Haven Square on Pet Day, built the way a film set is: the far side of
     the square as a terrace of shopfronts facing the lens, the café and
     the ice-cream parlour angled in at the sides, the fountain, stalls,
     lamp posts and bunting in between, the town's skyline beyond -- only
     what the camera sees, but all of that, down to the flower boxes. */
  function Builder(list) { this.parts = list; this.at(0, 0, 0, 0, 1); }
  Builder.prototype.at = function (x, y, z, yaw, k) {
    this.o = [x, y, z]; this.yaw = yaw || 0; this.k = k === undefined ? 1 : k;
    this.c = Math.cos(this.yaw); this.s = Math.sin(this.yaw);
    return this;
  };
  Builder.prototype.point = function (x, y, z) {
    var k = this.k;
    x *= k; y *= k; z *= k;
    return [this.o[0] + x * this.c + z * this.s, this.o[1] + y, this.o[2] - x * this.s + z * this.c];
  };
  Builder.prototype.add = function (t, x, y, z, sx, sy, sz, col, o) {
    var k = this.k;
    var p = { t: t, p: this.point(x, y, z), s: [sx * k, sy * k, sz * k], c: col };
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

  function mulberry(seed) {
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var t = Math.imul(seed ^ seed >>> 15, 1 | seed);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function pick(r, list) { return list[Math.floor(r() * list.length) % list.length]; }

  // the haven's own palette (static/js/family/haven.js), and the square's
  /* Everything behind the friends is in deep, rich colours -- jewel-toned
     shopfronts, dark slate paving, no white balloons or bunting -- so the
     cast's #ffdd45 skin and bright outfits stand clear of it. */
  var DARK = '#34373d', WOOD = '#7c4c2b', WHITE = '#b8ad99', SAND = '#b89c62',
      WATER = '#2f6fb8', METAL = '#6d737c', TRUNK = '#5e3b22';
  var PAVE = '#596173', PAVE2 = '#4c5365', KERB = '#3f4554', BRICK = '#7a3a2c', GRASS = '#2f7d3a';
  var LEAVES = ['#2f7d3a', '#3a8a40', '#2a6f35', '#41944a'];
  var PINES = ['#1f5a2a', '#24652f', '#1c5226'];
  // the decorations in a few coordinated hues rather than a rainbow
  var FLAGS = ['#b8456e', '#3f5fa8', '#2f7f7a', '#6a55a0'];
  var BALLOONS = ['#b8456e', '#3f5fa8', '#2f7f7a', '#6a55a0'];
  var BLOOMS = ['#ff5a8a', '#ffffff', '#b48cff', '#ff9f43', '#ff6fa8', '#7fd3ff'];

  // ---------------------------------------------------------------- haven props
  function lampPost(B, x, z, k) {
    B.at(x, 0, z, 0, k || 1);
    B.add('cyl', 0, 0.25, 0, 0.9, 0.5, 0.9, DARK);
    B.add('cyl', 0, 3.6, 0, 0.36, 6.6, 0.36, DARK);
    B.add('box', 0, 7.0, 0, 1.5, 0.5, 1.5, DARK);
    B.add('sph', 0, 6.55, 0, 0.9, 0.7, 0.9, '#fdfbf2');
    return B.point(0, 7.2, 0);
  }
  function bench(B, x, z, yaw) {
    B.at(x, 0, z, yaw);
    B.box(-1.6, 0, 0, 0.3, 1.1, 1.2, DARK);
    B.box(1.6, 0, 0, 0.3, 1.1, 1.2, DARK);
    B.box(0, 1.1, 0, 4.2, 0.35, 1.3, WOOD);
    B.box(0, 1.5, -0.55, 4.2, 1.1, 0.25, WOOD);
  }
  function planter(B, x, z, r, k) {
    B.at(x, 0, z, 0, k || 1);
    B.box(0, 0, 0, 1.7, 1.0, 1.7, '#5d636e', { st: 1 });
    B.box(0, 1.0, 0, 1.42, 0.1, 1.42, '#5b3a29');
    for (var i = 0; i < 6; i++) {
      var a = i / 6 * Math.PI * 2 + r(), d = 0.4 + r() * 0.14;
      B.add('sph', Math.sin(a) * d, 1.32, Math.cos(a) * d, 0.5, 0.42, 0.5, pick(r, BLOOMS));
    }
  }
  function ballTree(B, x, z, k, r, col) {
    B.at(x, 0, z, r() * 6.28, k);
    B.add('cyl', 0, 2.2, 0, 1.2, 4.4, 1.2, TRUNK);
    col = col || pick(r, LEAVES);
    B.add('sph', 0, 7.2, 0, 7, 6.6, 7, col);
    B.add('sph', 2.0, 6.4, 1.0, 4.0, 3.6, 4.0, col);
    B.add('sph', -1.9, 6.7, -0.8, 4.2, 3.8, 4.2, col);
  }
  function pine(B, x, z, k, r) {
    B.at(x, 0, z, r() * 6.28, k);
    var col = pick(r, PINES);
    B.add('cyl', 0, 1.1, 0, 1.1, 2.2, 1.1, TRUNK);
    [[6.4, 2.3, 1.8], [5.0, 2.1, 3.9], [3.6, 2.0, 5.8], [2.2, 1.7, 7.6]].forEach(function (t, i) {
      B.add('rbox', 0, t[2] + t[1] / 2, 0, t[0], t[1], t[0], i % 2 ? col : PINES[(i + 1) % 3]);
    });
  }
  function fountain(B, x, z, k) {
    B.at(x, 0, z, 0, k || 1);
    B.add('cyl', 0, 0.95, 0, 9.4, 1.9, 9.4, '#767c87', { st: 1 });
    B.add('cyl', 0, 1.93, 0, 8.2, 0.12, 8.2, WATER, { m: 'glass' });
    B.add('cyl', 0, 3.2, 0, 1.4, 2.6, 1.4, '#686e79');
    B.add('cyl', 0, 4.75, 0, 4.4, 0.7, 4.4, '#767c87', { st: 1 });
    B.add('cyl', 0, 5.13, 0, 3.7, 0.12, 3.7, WATER, { m: 'glass' });
    B.add('cyl', 0, 5.9, 0, 0.8, 1.6, 0.8, '#686e79');
    B.add('sph', 0, 6.85, 0, 1.3, 0.9, 1.3, '#767c87');
    // the water: a plume off the top and a ring of arcs falling into the bowl
    B.add('cyl', 0, 8.1, 0, 0.5, 2.2, 0.5, '#9cc0e0', { a: 0.55, m: 'glass', noShadow: 1 });
    B.add('sph', 0, 9.3, 0, 1.5, 0.9, 1.5, '#a6c6e2', { a: 0.5, m: 'glass', noShadow: 1 });
    for (var i = 0; i < 10; i++) {
      var a = i / 10 * Math.PI * 2;
      for (var j = 0; j < 5; j++) {
        var t = j / 4, rr = 0.6 + t * 1.5, yy = 9.1 - t * t * 3.6;
        B.add('sph', Math.sin(a) * rr, yy, Math.cos(a) * rr, 0.32, 0.32, 0.32, '#a6c6e2',
              { a: 0.55, m: 'glass', noShadow: 1 });
      }
    }
  }
  function boombox(B, x, z, yaw, k) {
    B.at(x, 0, z, yaw, k || 1);
    B.box(0, 0, 0, 3.4, 2.0, 1.4, '#2a2d33');
    B.add('cyl', -0.95, 1.0, 0.7, 1.1, 0.2, 1.1, '#8d939c', { r: [Math.PI / 2, 0, 0] });
    B.add('cyl', 0.95, 1.0, 0.7, 1.1, 0.2, 1.1, '#8d939c', { r: [Math.PI / 2, 0, 0] });
    B.box(0, 2.0, 0, 2.4, 0.3, 0.3, '#2a2d33');
    B.box(0, 1.6, 0.72, 0.8, 0.3, 0.1, '#7dff9a', { m: 'neon' });
  }
  function lemonadeStand(B, x, z, yaw) {
    B.at(x, 0, z, yaw);
    B.box(0, 0, 0, 5.6, 3.0, 2.6, WHITE);
    B.box(0, 0.4, 1.32, 5.2, 2.2, 0.1, '#c43f72');
    B.add('box', 0, 1.5, 1.4, 3.6, 1.1, 0.08, '#cbbfa9', { dec: 't~LEMONADE~#e8dccb~#b8305f~3.3' });
    B.box(0, 3.0, 0, 6.0, 0.35, 3.0, WOOD);
    [[-2.8, -1.3], [2.8, -1.3], [-2.8, 1.3], [2.8, 1.3]].forEach(function (p) {
      B.box(p[0], 3.3, p[1], 0.3, 3.4, 0.3, WHITE);
    });
    for (var s = 0; s < 6; s++) {
      B.add('box', -2.5 + s, 7.1, 0.2, 1.0, 0.3, 3.8, s % 2 ? WHITE : '#d8336a', { r: [0.32, 0, 0] });
    }
    B.add('cyl', -1.4, 3.85, 0.4, 0.9, 1.4, 0.9, '#d8b23a', { a: 0.85, m: 'glass' });
    B.add('cyl', 0.6, 3.75, 0.6, 0.5, 0.9, 0.5, '#d8b23a');
    B.add('cyl', 1.5, 3.75, 0.6, 0.5, 0.9, 0.5, '#d8b23a');
  }
  function apartment(B, x, z, yaw, colour, k) {
    B.at(x, 0, z, yaw, k);
    B.box(0, 0, 0, 13.6, 0.6, 9.6, '#5d636e', { st: 1 });
    B.box(0, 0.6, 0, 13, 13, 9, colour);
    B.box(0, 13.6, 0, 13.6, 0.8, 9.6, '#30343c');
    for (var fl = 0; fl < 3; fl++) {
      for (var c = 0; c < 4; c++) {
        var px = -4.8 + c * 3.2, py = 1.8 + fl * 4;
        B.box(px, py, 4.55, 2.4, 2.6, 0.3, WHITE);
        B.box(px, py + 0.25, 4.62, 1.9, 2.1, 0.3, '#4a6d90');
      }
    }
  }
  function house(B, x, z, yaw, wall, roof, k) {
    B.at(x, 0, z, yaw, k);
    B.box(0, 0, 0, 12.8, 0.6, 10.8, '#5d636e', { st: 1 });
    B.box(0, 0.6, 0, 12, 7, 10, wall);
    B.add('wedge', 0, 9.6, 2.75, 13.4, 4, 5.5, roof);
    B.add('wedge', 0, 9.6, -2.75, 13.4, 4, 5.5, roof, { r: [0, Math.PI, 0] });
    B.box(3.6, 9, -1.6, 1.6, 4, 1.6, '#6e3b2c');
    B.box(0, 0.6, 5.05, 3.2, 5.6, 0.3, '#6b4226');
    [[-3.8, 5.02], [3.8, 5.02]].forEach(function (w) {
      B.box(w[0], 3.0, w[1], 3.0, 2.8, 0.3, WHITE);
      B.box(w[0], 3.3, w[1] + 0.08, 2.4, 2.2, 0.3, '#4a6d90');
    });
  }
  function lighthouse(B, x, y, z, k) {
    B.at(x, y, z, 0, k);
    B.add('cyl', 0, 0.6, 0, 7.4, 1.2, 7.4, '#62676f', { st: 1 });
    var yy = 1.2;
    for (var i = 0; i < 5; i++) {
      var d = 5.2 - 1.4 * i / 5;
      B.add('cyl', 0, yy + 1.55, 0, d, 3.1, d, i % 2 ? WHITE : '#c4281c');
      yy += 3.1;
    }
    B.add('cyl', 0, yy + 0.25, 0, 5.4, 0.5, 5.4, DARK);
    B.add('cyl', 0, yy + 1.6, 0, 2.8, 2.6, 2.8, '#7fa6c8', { m: 'glass' });
    B.add('cone', 0, yy + 3.8, 0, 3.6, 2.2, 3.6, '#c4281c');
  }

  /* A Ferris wheel: two white A-frames, a rim of segments and spokes, and
     gondolas in every colour hanging level off the rim. */
  function ferrisWheel(parts, x, z, k) {
    var B = new Builder(parts);
    B.at(x, 0, z, 0, k);
    var R = 17, hub = 20.5, i;
    [-1, 1].forEach(function (side) {
      B.add('box', side * 5.2, hub / 2, 2.4, 0.9, hub * 1.06, 0.9, '#33406a', { r: [0, 0, side * 0.26] });
      B.add('box', side * 5.2, hub / 2, -2.4, 0.9, hub * 1.06, 0.9, '#33406a', { r: [0, 0, side * 0.26] });
      B.add('box', side * 5.2, hub / 2, 0, 0.6, hub * 1.06, 0.6, '#33406a', { r: [0, 0, side * 0.26] });
    });
    B.add('cyl', 0, hub, 0, 2.2, 5.6, 2.2, '#d8336a', { r: [Math.PI / 2, 0, 0] });
    var n = 44;
    for (i = 0; i < n; i++) {
      var a = (i + 0.5) / n * Math.PI * 2;
      B.add('box', Math.sin(a) * R, hub + Math.cos(a) * R, 1.2, 0.55, 2 * Math.PI * R / n + 0.1, 0.55,
            '#33406a', { r: [0, 0, -a] });
      B.add('box', Math.sin(a) * R, hub + Math.cos(a) * R, -1.2, 0.55, 2 * Math.PI * R / n + 0.1, 0.55,
            '#33406a', { r: [0, 0, -a] });
    }
    var cols = ['#e0336e', '#2f62d8', '#2f9a4a', '#7e45cf', '#f06a28', '#16917a'];
    for (i = 0; i < 12; i++) {
      var b = i / 12 * Math.PI * 2;
      B.add('box', Math.sin(b) * R / 2, hub + Math.cos(b) * R / 2, 1.2, 0.3, R, 0.3, '#33406a', { r: [0, 0, -b] });
      B.add('box', Math.sin(b) * R / 2, hub + Math.cos(b) * R / 2, -1.2, 0.3, R, 0.3, '#33406a', { r: [0, 0, -b] });
      var gx = Math.sin(b) * R, gy = hub + Math.cos(b) * R;
      B.add('rbox', gx, gy - 2.0, 0, 2.6, 2.4, 2.6, cols[i % cols.length]);
      B.add('box', gx, gy - 0.5, 0, 0.25, 1.2, 0.25, '#33406a');
      B.add('box', gx, gy - 1.7, 1.32, 1.8, 0.9, 0.1, '#5d82a6');
    }
  }

  // ---------------------------------------------------------------- shopfronts
  /* A shopfront in the haven's manner: a studded plinth, a shop window and
     a door under a striped awning, the shop's sign, upper floors of framed
     windows with flower boxes, a cornice, and a roof -- in the building's
     own frame (x across, z out of the front, y up). */
  function shopfront(B, x, z, yaw, o, r) {
    var w = o.w, fl = o.floors || 2, gh = 5.4, uh = 4.4;
    var H = gh + (fl - 1) * uh, d = o.depth || 9;
    var trim = o.trim || '#b8ad99';
    B.at(x, 0, z, yaw, o.k || 1);
    // the body, the plinth it stands on, a band between floors
    B.box(0, 0, -d / 2, w, H, d, o.wall);
    B.box(0, 0, 0.12, w + 0.3, 0.55, 0.5, '#525866', { st: 1 });
    for (var f = 1; f < fl; f++) B.box(0, gh + (f - 1) * uh - 0.25, 0.08, w + 0.2, 0.4, 0.35, trim);
    // the shop: a wide window, a door, a step
    var ww = w * 0.52, wx = -w * 0.14;
    B.box(wx, 0.55, 0.06, ww + 0.5, 3.5, 0.3, trim);
    B.box(wx, 0.85, 0.16, ww, 2.9, 0.22, o.glass || '#3e5f80', { m: 'glass' });
    B.box(wx, 0.85, 0.2, 0.18, 2.9, 0.22, trim);
    // a display inside the window: the shop's own colours on a shelf
    if (o.display) {
      for (var di = 0; di < 4; di++) {
        B.add(o.displayMesh || 'sph', wx - ww * 0.36 + di * ww * 0.24, 1.55, -0.05,
              0.8, 0.8, 0.6, o.display[di % o.display.length]);
      }
    }
    var dx = w * 0.33;
    B.box(dx, 0.55, 0.06, 2.6, 4.0, 0.3, trim);
    B.box(dx, 0.55, 0.14, 2.1, 3.7, 0.26, o.door || '#4a3a5a');
    B.add('sph', dx + 0.65, 2.3, 0.32, 0.25, 0.25, 0.25, '#f2c230', { m: 'metal' });
    // the awning: slats in two colours, sloping out over the window, a valance
    var aw = o.awningW || (w * 0.9), n = Math.max(4, Math.round(aw / 1.0));
    for (var s = 0; s < n; s++) {
      var col = s % 2 ? o.awning[1] : o.awning[0];
      B.add('box', -aw / 2 + (s + 0.5) * aw / n, 4.75, 1.15, aw / n + 0.02, 0.16, 2.5, col,
            { r: [0.42, 0, 0] });
      B.add('box', -aw / 2 + (s + 0.5) * aw / n, 4.05, 2.28, aw / n + 0.02, 0.5, 0.08, col);
    }
    // the sign, over the awning
    if (o.sign) {
      var sw = o.signW || w * 0.72;
      B.box(0, 5.35, 0.14, sw + 0.3, 1.5, 0.22, trim);
      B.box(0, 5.45, 0.24, sw, 1.3, 0.2, o.sign[1],
            { dec: 't~' + o.sign[0] + '~' + o.sign[1] + '~' + o.sign[2] + '~' + (sw / 1.3).toFixed(2) });
    }
    // upper floors: framed windows, sills, boxes of flowers
    var nw = o.windows || 3;
    for (f = 1; f < fl; f++) {
      var wy = gh + (f - 1) * uh + 0.75;
      for (var i = 0; i < nw; i++) {
        var px = -w / 2 + (i + 0.5) * w / nw;
        B.box(px, wy, 0.06, 2.3, 2.9, 0.3, trim);
        B.box(px, wy + 0.22, 0.14, 1.8, 2.46, 0.24, '#4a6d90', { m: 'glass' });
        B.box(px, wy + 0.22, 0.18, 0.14, 2.46, 0.24, trim);
        B.box(px, wy - 0.25, 0.32, 2.6, 0.2, 0.6, trim);
        if ((i + f) % 2 === 0 || o.flowerAll) {
          B.box(px, wy - 0.15 - 0.55, 0.42, 2.2, 0.55, 0.62, WOOD);
          for (var b = 0; b < 4; b++) {
            B.add('sph', px - 0.75 + b * 0.5, wy - 0.05, 0.48 + (b % 2) * 0.08, 0.5, 0.42, 0.5,
                  b % 2 ? '#3f9c48' : pick(r, BLOOMS));
          }
        }
        if (o.shutters) {
          B.box(px - 1.35, wy, 0.1, 0.42, 2.9, 0.2, o.shutters);
          B.box(px + 1.35, wy, 0.1, 0.42, 2.9, 0.2, o.shutters);
        }
      }
    }
    // the cornice, and the roof
    B.box(0, H, 0.1, w + 0.7, 0.5, 0.9, trim);
    B.box(0, H - 0.4, 0.05, w + 0.4, 0.4, 0.6, o.wall);
    if (o.roof === 'gable') {
      B.add('wedge', 0, H + 0.5 + 1.9, -d * 0.25 + 0.4, w + 0.6, 3.8, d * 0.5, o.roofCol);
      B.add('wedge', 0, H + 0.5 + 1.9, -d * 0.75 + 0.4, w + 0.6, 3.8, d * 0.5, o.roofCol,
            { r: [0, Math.PI, 0] });
    } else if (o.roof === 'mansard') {
      B.box(0, H + 0.5, -d / 2 + 0.6, w + 0.2, 2.6, d - 0.6, o.roofCol);
      for (var m = 0; m < 2; m++) {
        var mx = -w * 0.22 + m * w * 0.44;
        B.box(mx, H + 0.9, 0.3, 1.8, 1.9, 0.6, trim);
        B.box(mx, H + 1.1, 0.5, 1.3, 1.4, 0.3, '#4a6d90');
      }
    } else {
      B.box(0, H + 0.5, 0.05, w + 0.3, 0.9, 0.5, trim);
    }
    if (o.chimney) B.box(w * 0.3, H + 1, -d * 0.55, 1.4, 4.2, 1.4, '#6e3b2c');
    return { top: H, B: B };
  }

  /* String a line of bunting from a to b: a cord, sagging, and pennants of
     every colour hanging off it, a little turned in the breeze. */
  function bunting(parts, a, b, sag, r, size) {
    size = size || 1;
    var d = sub(b, a), len = Math.hypot(d[0], d[1], d[2]);
    var n = Math.max(4, Math.round(len / (1.25 * size)));
    var yaw = Math.atan2(d[0], d[2]) - Math.PI / 2;
    var prev = a;
    for (var i = 1; i <= 24; i++) {
      var t = i / 24;
      var q = [a[0] + d[0] * t, a[1] + d[1] * t - Math.sin(Math.PI * t) * sag, a[2] + d[2] * t];
      var seg = sub(q, prev), sl = Math.hypot(seg[0], seg[1], seg[2]);
      parts.push({ t: 'box', p: scale(add(q, prev), 0.5), s: [0.06, 0.06, sl], c: '#f4efe4',
                   r: [-Math.asin(seg[1] / sl), Math.atan2(seg[0], seg[2]), 0], noShadow: 1 });
      prev = q;
    }
    for (var j = 0; j < n; j++) {
      var u = (j + 0.5) / n;
      var p = [a[0] + d[0] * u, a[1] + d[1] * u - Math.sin(Math.PI * u) * sag, a[2] + d[2] * u];
      var col = FLAGS[(j + Math.floor(r() * 2)) % FLAGS.length];
      parts.push({ t: 'tri', p: add(p, [0, -0.46 * size, 0]), s: [0.95 * size, 1.1 * size, 1],
                   c: col, r: [(r() - 0.5) * 0.5, yaw + (r() - 0.5) * 0.5, Math.PI + (r() - 0.5) * 0.25],
                   noShadow: 1 });
    }
  }
  /* A bunch of balloons tied at ``knot``, floating ``up`` on their strings. */
  function balloonBunch(parts, knot, n, up, r, spread, k) {
    k = k || 1;
    for (var i = 0; i < n; i++) {
      var a = i / n * Math.PI * 2 + r() * 0.6;
      var top = add(knot, [Math.sin(a) * spread * (0.5 + r() * 0.5), up * (0.8 + r() * 0.35),
                           Math.cos(a) * spread * 0.6 * (0.5 + r() * 0.5)]);
      parts.push({ t: 'balloon', p: add(top, [0, 0.75 * k, 0]), s: [1.25 * k, 1.5 * k, 1.25 * k],
                   c: pick(r, BALLOONS), r: [(r() - 0.5) * 0.4, r() * 6.28, (r() - 0.5) * 0.4] });
      line(parts, knot, top, '#f7f1e3', 0.03, 0.02);
    }
  }
  /* A string from a to b (a balloon's, a kite's), sagging a little. */
  function line(parts, a, b, colour, w, sag) {
    var n = 12, prev = a, d = sub(b, a), len = Math.hypot(d[0], d[1], d[2]);
    for (var k = 1; k <= n; k++) {
      var t = k / n;
      var q = [a[0] + d[0] * t, a[1] + d[1] * t - Math.sin(Math.PI * t) * len * (sag || 0), a[2] + d[2] * t];
      var seg = sub(q, prev), sl = Math.hypot(seg[0], seg[1], seg[2]);
      parts.push({ t: 'box', p: scale(add(q, prev), 0.5), s: [w, w, sl], c: colour,
                   r: [-Math.asin(seg[1] / sl), Math.atan2(seg[0], seg[2]), 0], noShadow: 1 });
      prev = q;
    }
  }
  /* A café table under a parasol. */
  function cafeTable(B, x, z, cols) {
    B.at(x, 0, z, 0);
    B.add('cyl', 0, 0.05, 0, 1.4, 0.1, 1.4, DARK);
    B.add('cyl', 0, 1.3, 0, 0.18, 2.5, 0.18, DARK);
    B.add('cyl', 0, 2.6, 0, 2.6, 0.14, 2.6, WHITE);
    B.add('cyl', 0, 4.4, 0, 0.12, 3.6, 0.12, '#8f877a');
    B.add('cone', 0, 6.35, 0, 6.2, 1.3, 6.2, cols[0]);
    for (var i = 0; i < 8; i++) {
      var a = i / 8 * Math.PI * 2;
      B.add('box', Math.sin(a) * 2.95, 5.6, Math.cos(a) * 2.95, 1.0, 0.45, 0.08, i % 2 ? cols[1] : cols[0],
            { r: [0, a, 0] });
    }
    B.add('cyl', 0.5, 2.85, 0.2, 0.36, 0.5, 0.36, '#ff8fb8');
    B.add('cyl', -0.6, 2.85, -0.1, 0.36, 0.5, 0.36, '#9fe0ff');
  }
  /* A market stall: a counter, a striped canopy, goods on top. */
  function stall(B, x, z, yaw, cols, goods, sign) {
    B.at(x, 0, z, yaw);
    B.box(0, 0, 0, 5.0, 2.6, 2.4, WHITE);
    B.box(0, 0.3, 1.22, 4.6, 2.0, 0.08, cols[0]);
    if (sign) B.add('box', 0, 1.3, 1.3, 3.4, 1.0, 0.06, '#cbbfa9', { dec: 't~' + sign + '~#e8dccb~' + cols[0] + '~3.4' });
    [[-2.4, -1.1], [2.4, -1.1], [-2.4, 1.1], [2.4, 1.1]].forEach(function (p) {
      B.box(p[0], 2.6, p[1], 0.25, 3.4, 0.25, WHITE);
    });
    for (var s = 0; s < 5; s++) {
      B.add('box', -2.0 + s, 6.35, 0.25, 1.0, 0.25, 3.4, s % 2 ? WHITE : cols[0], { r: [0.3, 0, 0] });
    }
    (goods || []).forEach(function (g, i) {
      B.add(g[0], -1.6 + i * 1.05, 2.6 + g[2] / 2, 0.3, g[1], g[2], g[1], g[3]);
    });
  }
  /* A hot-air balloon: a striped envelope, a basket under it. */
  function hotAirBalloon(parts, at, k, cols) {
    for (var i = 0; i < 8; i++) {
      var a = i / 8 * Math.PI;
      parts.push({ t: 'sph', p: at, s: [8 * k, 9.4 * k, 1.6 * k], c: cols[i % cols.length],
                   r: [0, a, 0], noShadow: 1 });
    }
    parts.push({ t: 'cone', p: add(at, [0, -5.6 * k, 0]), s: [4.6 * k, 3.2 * k, 4.6 * k], c: cols[0],
                 r: [Math.PI, 0, 0], noShadow: 1 });
    parts.push({ t: 'box', p: add(at, [0, -8.6 * k, 0]), s: [1.8 * k, 1.4 * k, 1.8 * k], c: '#a0683a',
                 dec: 'wicker', dw: 1, noShadow: 1 });
  }
  /* The haven itself, floating over the town. */
  function floatingIsland(B, x, y, z, k, r) {
    B.at(x, y, z, 0.4, k);
    B.add('cyl', 0, 0, 0, 44, 3, 44, '#3f8f45', { st: 1 });
    B.add('cyl', 0, -1.4, 0, 47, 1.6, 47, SAND);
    B.add('cyl', 0, -5.6, 0, 40, 7, 40, '#7b5a3c');
    B.add('cone', 0, -19, 0, 30, 20, 30, '#77797e', { r: [Math.PI, 0, 0] });
    B.add('box', 19, -12, 8, 3, 24, 1.2, '#8fb6d8', { a: 0.6, m: 'glass', noShadow: 1 });
    var spots = [B.point(-4, 0, -3), B.point(8, 0, 4), B.point(-10, 0, 6)];
    // the house and two trees stand on the island: built at the ground, lifted up
    function lifted(fn) {
      var start = B.parts.length;
      fn();
      for (var j = start; j < B.parts.length; j++) B.parts[j].p[1] += y + 1.5 * k;
    }
    lifted(function () { house(B, spots[0][0], spots[0][2], 0.9, '#b07a5a', '#8f2f4f', k * 0.95); });
    lifted(function () { ballTree(B, spots[1][0], spots[1][2], k * 1.05, r); });
    lifted(function () { ballTree(B, spots[2][0], spots[2][2], k * 0.9, r); });
  }

  // ---------------------------------------------------------------- the square
  function buildSet(parts, r) {
    var B = new Builder(parts);
    var i;

    // ---- the ground: the square's paving, studded, in bands of two greys
    B.at(0, 0, 0, 0);
    B.box(0, -1.2, -20, 220, 1.2, 100, PAVE, { st: 1 });
    for (i = -6; i <= 6; i++) B.box(i * 8.6, -1.2, -18, 1.4, 1.218, 96, PAVE2, { st: 1 });
    // a ring of brick round the fountain, and the fountain itself
    B.add('cyl', -9, 0.01, -27, 17, 0.06, 17, BRICK, { st: 1 });
    B.add('cyl', -9, 0.02, -27, 13.2, 0.06, 13.2, PAVE, { st: 1 });
    fountain(B, -9, -27, 1.0);
    // the far kerb and the pavement in front of the shops
    B.box(0, 0, -45.5, 220, 0.45, 5, '#4e5566', { st: 1 });
    B.box(0, 0, -43.2, 220, 0.5, 0.4, KERB);
    // grass verges with flowers at the far ends of the square
    B.box(-58, 0, -34, 26, 0.3, 14, GRASS, { st: 1, m: 'grass' });
    B.box(60, 0, -36, 26, 0.3, 14, GRASS, { st: 1, m: 'grass' });

    // ---- the far side of the square: a terrace of shops facing the lens
    var row = [
      { x: -52, w: 13, o: { wall: '#a8405f', floors: 3, roof: 'gable', roofCol: '#2a3352', awning: ['#d8336a', '#a89c86'],
                           sign: ['BAKERY', '#cbbfa9', '#a8304f'], display: ['#e8a8b8', '#e0d0b0', '#d87a9a'],
                           displayMesh: 'cyl', shutters: '#7d2a45', chimney: 1 } },
      { x: -38.5, w: 13, o: { wall: '#1e7a6c', floors: 3, roof: 'mansard', roofCol: '#173e52', awning: ['#e0336e', '#a89c86'],
                             sign: ['PET ZONE', '#e0336e', '#fff4f8'], display: ['#cbbfa9', '#e06a98', '#5fb0d8', '#9a7ad8'],
                             flowerAll: 1 } },
      { x: -25, w: 12, o: { wall: '#4f3d8f', floors: 2, roof: 'gable', roofCol: '#7a2a45', awning: ['#6a4fd8', '#a89c86'],
                           sign: ['HAT SHOP', '#cbbfa9', '#4f3d8f'], display: ['#2a2d33', '#c43f6a', '#2f62d8'],
                           displayMesh: 'cyl', shutters: '#3a2c6e' } },
      { x: -12, w: 12, o: { wall: '#2f5f4f', floors: 2, roof: 'flat', awning: ['#16917a', '#a89c86'],
                           sign: ['FLOWERS', '#16917a', '#f2efe6'], display: ['#e0336e', '#cbbfa9', '#9a7ad8', '#f06a28'] } },
      { x: 1, w: 12, o: { wall: '#8f4a35', floors: 2, roof: 'gable', roofCol: '#22345e', awning: ['#2f62d8', '#a89c86'],
                         sign: ['BOOKS', '#2f62d8', '#f2efe6'], display: ['#c43f6a', '#2f62d8', '#16917a'],
                         displayMesh: 'box', shutters: '#22345e' } },
      { x: 14, w: 12, o: { wall: '#2c558f', floors: 3, roof: 'mansard', roofCol: '#1c2a4a', awning: ['#a89c86', '#d8433a'],
                          sign: ['TOY SHOP', '#d8433a', '#fff4ee'], display: ['#e0336e', '#2f9fd8', '#2f9a4a', '#7e45cf'],
                          displayMesh: 'box', flowerAll: 1 } },
      { x: 27.5, w: 13, o: { wall: '#3b6b3b', floors: 2, roof: 'gable', roofCol: '#7a3828', awning: ['#2f9a4a', '#a89c86'],
                            sign: ['GREENGROCER', '#cbbfa9', '#245f34'], display: ['#f06a28', '#4fae4f', '#c4283d'],
                            shutters: '#1f4f2a', chimney: 1 } },
      { x: 41, w: 12, o: { wall: '#6a2f7a', floors: 3, roof: 'flat', awning: ['#b04fd8', '#a89c86'],
                          sign: ['ARCADE', '#2a1640', '#ff6bf0'], display: ['#3fc8d8', '#d84fc8', '#4fc87a'] } },
      { x: 54, w: 12, o: { wall: '#246a72', floors: 2, roof: 'gable', roofCol: '#2a3352', awning: ['#16917a', '#a89c86'],
                          sign: ['GIFTS', '#cbbfa9', '#1d6a62'], display: ['#e0336e', '#cbbfa9', '#2f62d8'] } }
    ];
    row.forEach(function (b) { b.o.w = b.w; shopfront(B, b.x, -48, 0, b.o, r); });
    // a balcony on the toy shop with flags, a hanging basket on the pet shop
    B.at(14, 0, -48, 0);
    B.box(0, 5.15, 0.9, 8.4, 0.35, 1.8, WHITE);
    for (i = 0; i < 15; i++) B.box(-4.0 + i * 0.57, 5.5, 1.75, 0.14, 1.3, 0.14, WHITE);
    B.box(0, 6.8, 1.75, 8.4, 0.18, 0.2, WHITE);

    // ---- beyond: the clock tower, the town's tall buildings, hills, the haven
    B.at(31, 0, -70, -0.15);
    B.box(0, 0, 0, 9, 26, 9, '#a69a88');
    B.box(0, 26, 0, 10, 1.0, 10, '#8a7f70');
    B.box(0, 27, 0, 7.6, 6, 7.6, '#a69a88');
    B.add('box', 0, 30, 3.85, 5.4, 5.4, 0.2, '#ffffff', { dec: 'clockface' });
    B.box(0, 27.1, 3.9, 6.0, 0.35, 0.3, '#22408a');
    B.box(0, 32.55, 3.9, 6.0, 0.35, 0.3, '#22408a');
    B.box(-2.85, 27.1, 3.9, 0.35, 5.8, 0.3, '#22408a');
    B.box(2.85, 27.1, 3.9, 0.35, 5.8, 0.3, '#22408a');
    B.add('cone', 0, 36.5, 0, 10.5, 7.5, 10.5, '#22408a');
    B.add('sph', 0, 40.6, 0, 0.9, 0.9, 0.9, '#f2c230', { m: 'metal' });
    for (i = 0; i < 4; i++) B.box(-2.6 + i * 1.75, 6 + 6 * (i % 2), 4.55, 1.2, 2.8, 0.2, '#4a6d90');
    ferrisWheel(parts, -42, -98, 1.15);
    apartment(B, -40, -86, 0.1, '#5b467f', 1.5);
    apartment(B, 58, -80, -0.2, '#35608a', 1.4);
    apartment(B, 12, -92, 0, '#8f513f', 1.3);
    house(B, -72, -74, 0.4, '#b07a5a', '#8f2f4f', 1.2);
    house(B, -24, -84, -0.1, '#5a7fa8', '#24408f', 1.25);
    house(B, 46, -112, 0.2, '#6f8f55', '#7a3828', 1.2);
    // hills and trees round the town, and far mountains
    [[-170, -260, 110, 40, '#3f7f45'], [-40, -330, 140, 46, '#4a8a4c'], [150, -280, 120, 38, '#3f7a44'],
     [300, -380, 160, 52, '#548f55'], [-320, -400, 170, 56, '#5a9458']].forEach(function (h) {
      B.at(0, 0, 0, 0);
      B.add('sph', h[0], -6, h[1], h[2] * 2, h[3] * 2, h[2] * 1.3, h[4], { m: 'grass' });
    });
    for (i = 0; i < 46; i++) {
      var tx = (r() - 0.5) * 300, tz = -100 - r() * 120;
      if (Math.abs(tx - 30) < 14 && tz > -110) continue;
      if (r() < 0.45) pine(B, tx, tz, 1.4 + r() * 1.1, r);
      else ballTree(B, tx, tz, 1.2 + r() * 0.8, r);
    }
    for (i = 0; i < 9; i++) house(B, -120 + i * 30 + (r() - 0.5) * 8, -170 - r() * 30, (r() - 0.5),
                                ['#b07a5a', '#5a7fa8', '#6f8f55', '#a85a7a'][i % 4],
                                ['#8f2f4f', '#24408f', '#7a3828', '#1d5f5a'][i % 4], 1.3);
    lighthouse(B, 132, 10, -300, 2.2);
    [[-520, -1000, 300, 170, '#5f78a8'], [-160, -1100, 340, 210, '#6a82b0'], [260, -1050, 320, 180, '#5c75a6'],
     [640, -980, 280, 150, '#7188b6']].forEach(function (m) {
      B.at(0, 0, 0, 0);
      B.add('cone', m[0], -6 + m[3] / 2, m[1], m[2] * 2, m[3], m[2] * 1.6, m[4]);
      B.add('cone', m[0], -6 + m[3] * 0.86, m[1] + 2, m[2] * 0.62, m[3] * 0.3, m[2] * 0.5, '#c9d3e6');
    });
    floatingIsland(B, -118, 64, -250, 0.55, r);
    hotAirBalloon(parts, [64, 46, -170], 1.15, ['#e0336e', '#7e45cf', '#2f62d8', '#16917a']);
    hotAirBalloon(parts, [-62, 58, -260], 1.3, ['#2f9a4a', '#f06a28', '#7e45cf', '#e0336e']);
    hotAirBalloon(parts, [140, 70, -330], 1.4, ['#f06a28', '#16917a', '#2f62d8', '#c4329a']);

    // ---- the café on the left, angled in, and its terrace
    var cafe = shopfront(B, -26, -16, 0.95, { w: 15, floors: 3, wall: '#2a5590', roof: 'mansard', roofCol: '#1a2848',
                                             awning: ['#2f62d8', '#a89c86'], sign: ['CAFE', '#cbbfa9', '#22408a'],
                                             display: ['#e0d0b0', '#e8a8b8', '#9a7ad8'], displayMesh: 'cyl',
                                             flowerAll: 1, depth: 10 }, r);
    cafeTable(B, -18.5, -10.5, ['#d8336a', '#a89c86']);
    cafeTable(B, -16.5, -19.5, ['#2f62d8', '#a89c86']);
    cafeTable(B, -23, -27, ['#d8336a', '#a89c86']);
    // ---- the ice-cream parlour on the right, a giant cone on its roof
    var ice = shopfront(B, 27, -14, -0.95, { w: 15, floors: 2, wall: '#a33f68', roof: 'flat', awning: ['#d8433a', '#a89c86'],
                                            sign: ['ICE CREAM', '#d8433a', '#fff4ee'],
                                            display: ['#e06a98', '#4fb894', '#e0d0b0', '#9a7ad8'], depth: 10,
                                            shutters: '#6e2442' }, r);
    B.at(27, 0, -14, -0.95);
    B.add('cone', 0, ice.top + 3.9, 1.0, 3.0, 5.4, 3.0, '#b87a40', { r: [Math.PI, 0, 0] });
    B.add('sph', 0, ice.top + 7.4, 1.0, 3.6, 2.8, 3.6, '#d85a8c');
    B.add('sph', 0, ice.top + 9.3, 1.0, 3.0, 2.4, 3.0, '#3fa886');
    B.add('sph', 0, ice.top + 10.8, 1.0, 0.9, 0.9, 0.9, '#e6233d');

    // ---- in the square: stalls, the lemonade stand, the dance floor, benches
    lemonadeStand(B, 15, -27, -0.25);
    stall(B, -27.5, -36, 0.5, ['#8a3fb8'], [['sph', 0.8, 0.8, '#e0336e'], ['sph', 0.8, 0.8, '#2f62d8'],
                                             ['sph', 0.8, 0.8, '#2f9a4a'], ['sph', 0.8, 0.8, '#f06a28']], 'BALLOONS');
    stall(B, 30, -33, -0.45, ['#c43a32'], [['cyl', 0.7, 0.9, '#d9c9a8'], ['cyl', 0.7, 0.9, '#d8a0b0'],
                                            ['cyl', 0.7, 0.9, '#c9b89a']], 'TREATS');
    // the dance floor and its speakers, by the toy shop
    B.at(5, 0, -36, 0);
    var tiles = ['#b8308f', '#2a8fbf', '#3f9f5a', '#7a4fbf'];
    for (i = 0; i < 4; i++) for (var j = 0; j < 3; j++) {
      B.box(-4.5 + i * 3, 0, -3 + j * 3, 2.9, 0.22, 2.9, tiles[(i + j) % 4], { st: 1 });
    }
    boombox(B, 12.2, -38.5, -0.4, 1.3);
    bench(B, -18, -37, 0.3);
    bench(B, 21, -40, -0.2);
    planter(B, -2, -42, r);
    planter(B, 9, -42, r);
    planter(B, -30, -40, r, 1.2);
    ballTree(B, -38, -32, 0.62, r);
    ballTree(B, 40, -30, 0.6, r);
    ballTree(B, -4, -41.8, 0.45, r);

    // ---- lamp posts round the square, every one with balloons and bunting
    var lamps = [[-14, -6], [16, -5], [-21, -30], [22, -29], [-3, -38], [9, -38]];
    var tops = lamps.map(function (l) { return lampPost(B, l[0], l[1], 1.15); });
    tops.forEach(function (t, k) {
      balloonBunch(parts, add(t, [0, 0.4, 0]), 4 + (k % 3), 2.4, r, 1.4);
    });
    // bunting: across the square from the café to the parlour, and lamp to lamp
    bunting(parts, B.at(-26, 0, -16, 0.95).point(3.5, 12.6, 0.2), B.at(27, 0, -14, -0.95).point(-3.5, 9.6, 0.2), 2.2, r, 0.85);
    bunting(parts, tops[2], tops[4], 1.1, r, 0.8);
    bunting(parts, tops[5], tops[3], 1.1, r, 0.8);
    bunting(parts, [-46, 13.5, -47.6], [-14, 10.4, -47.6], 1.6, r, 0.9);
    bunting(parts, [8, 10.4, -47.6], [48, 13.5, -47.6], 1.6, r, 0.9);
    // a balloon arch over the far side of the square, the Pet Day sign at its crown
    var archCols = ['#b8456e', '#3f5fa8', '#2f7f7a', '#6a55a0'];
    var ax0 = -15.5, ax1 = 17.5, az = -38, peak = 23.5, nA = 46;
    for (i = 0; i <= nA; i++) {
      var tA = i / nA, xA = ax0 + (ax1 - ax0) * tA, yA = peak * (1 - Math.pow(2 * tA - 1, 2)) + 0.6;
      var slope = -peak * 2 * (2 * tA - 1) * 2 / (ax1 - ax0);
      var nrm = norm([-slope, 1, 0]);
      for (var b2 = 0; b2 < 4; b2++) {
        var ang = b2 / 4 * Math.PI * 2 + i * 0.7;
        var off = add(scale(nrm, Math.cos(ang) * 0.75), [0, 0, Math.sin(ang) * 0.75]);
        parts.push({ t: 'sph', p: add([xA, yA, az], off), s: [1.25, 1.35, 1.25], c: archCols[(i + b2) % archCols.length] });
      }
    }
    B.at(1, 0, az + 0.2, 0);
    B.add('box', 0, peak - 1.2, 0.9, 11.2, 3.1, 0.3, '#ff4f86', { dec: 't~PET DAY!~#ff4f86~#ffffff~3.6' });
    B.add('box', 0, peak - 1.2, 0.75, 11.8, 3.6, 0.2, '#cbbfa9');

    // ---- in front of the lens: a planter of flowers at the left, balloons
    // tied to a post at the right -- soft shapes framing the bottom corners
    planter(B, -13.2, 10.5, r, 1.7);
    B.at(14.5, 0, 9.5, 0);
    B.add('cyl', 0, 2.2, 0, 0.3, 4.4, 0.3, WHITE);
    balloonBunch(parts, [14.5, 4.4, 9.5], 5, 3.0, r, 1.4, 1.1);
    // chalk drawings on the paving where everybody is: a heart, paw prints
    B.at(0.4, 0.012, 5.6, 0.15);
    B.add('heart', 0, 0, 0, 2.6, 2.4, 0.02, '#c98aa8', { r: [-Math.PI / 2, 0, 0], noShadow: 1 });
    for (i = 0; i < 6; i++) {
      var px = -6 + i * 1.6, pz = 1.5 + Math.sin(i * 1.3) * 0.6;
      B.add('cyl', px, 0, pz, 0.62, 0.02, 0.5, '#8f9ab0', { noShadow: 1 });
      for (var t2 = 0; t2 < 3; t2++) {
        B.add('cyl', px - 0.3 + t2 * 0.3, 0, pz - 0.48, 0.2, 0.02, 0.2, '#8f9ab0', { noShadow: 1 });
      }
    }
    return { cafe: cafe, ice: ice };
  }

  // ================================================================ choreography
  /* A pet placed so her head lands at ``head``: placed by her waist, then
     moved by however far her head missed. */
  function petByHead(spec, head) {
    spec.waist = spec.waist || head;
    for (var i = 0; i < 4; i++) {
      var pl = petPlacement(spec);
      spec.waist = add(spec.waist, sub(head, pl.headCentre));
    }
    return spec;
  }

  function buildCast(parts, say) {
    var P = petLooks();
    var LOOK = CAM.eye;
    var cast = {}, specs = {};
    function player(key, extra) {
      var d = dressed(key);
      var o = { name: key, body: d.body, items: d.items, look: LOOK };
      for (var k in extra) o[k] = extra[k];
      return o;
    }
    function pet(key, extra) {
      var s = P[key], o = { species: s.species, items: s.items, colors: s.colors, look: LOOK };
      for (var k in extra) o[k] = extra[k];
      return o;
    }
    var B = new Builder(parts);

    // ------------------------------------------------ the bench in the middle
    var benchAt = [0.55, 0, 0.1];
    B.at(benchAt[0], 0, benchAt[2], 0);
    B.box(-1.6, 0, 0, 0.3, 1.1, 1.2, DARK);
    B.box(1.6, 0, 0, 0.3, 1.1, 1.2, DARK);
    B.box(0, 1.1, 0, 4.4, 0.35, 1.3, WOOD);
    B.box(0, 1.5, -0.55, 4.4, 1.1, 0.25, WOOD);
    // Max's boombox, left on the end of the bench
    boombox(B, 1.6, 0.0, -0.3, 0.55);
    B.parts.slice(-6).forEach(function (q) { q.p[1] += 1.45; });

    // ------------------------------------------------ Lily up on the bench, Mochi on her shoulders
    var lily = player('lily', { at: [0.2, 1.45, 0.25], yaw: 0.1, lean: [-0.04, 0.06],
                                chest: [0.06, -0.06, 0.05], head: [0, 0, -0.08], legs: [-0.2, 0.17],
                                armR: { swing: Math.PI - 0.16, roll: -0.34 },
                                armL: { swing: Math.PI - 0.12, roll: 0.58 } });
    var Fl = avatarFrame(lily);
    specs.lily = lily;

    // ------------------------------------------------ Leo and Ember leap for a high five (left)
    var leo = player('leo', { at: [-4.75, 2.75, -0.75], yaw: 0.3, lean: [-0.15, -0.08],
                              chest: [0.1, -0.08, 0.06], head: [0, 0, 0.08], legs: [-1.0, 0.72],
                              stance: { legRoll: -0.05 } });
    var Fo = avatarFrame(leo);
    var five = add(Fo.shoulder(-1), scale(norm(apply(Fo.Rb, [-0.86, 0.05, 0.48])), Fo.armLength * 0.98));
    leo.armR = { target: five };
    leo.armL = { target: add(Fo.shoulder(1), apply(Fo.Rb, [-0.3, 1.9, 0.2])) };
    leo.hold = { id: 'use_ny22_confetti_cannon', side: 1 };
    specs.leo = leo;

    // ------------------------------------------------ Nova twirls with her glow sticks (right)
    var nova = player('nova', { at: [8.45, 0, -0.45], yaw: -0.5, lean: [0.06, -0.2],
                                chest: [0.3, -0.06, -0.14], head: [0, 0, -0.1], lookLimit: 1.2,
                                legs: [0.85, 0.0], stance: { legRoll: -0.18, legPinch: -0.1 },
                                armR: { swing: -0.15, roll: -1.32 },
                                armL: { swing: -0.35, roll: 2.05 },
                                hold: { id: 'use_ny25_glowstick', side: 1 } });
    specs.nova = nova;

    // ------------------------------------------------ Ivy and Luna, cheek to cheek (front left)
    var ivy = player('ivy', { at: [-3.35, -1.25, 3.75], yaw: 0.28, sit: true, lean: [0.04, 0.0],
                              chest: [-0.12, 0.04, -0.06], head: [0, 0, 0.22], lookLimit: 1.15,
                              legs: [1.42, 1.36], stance: { legRoll: 0.08 } });
    var Fi = avatarFrame(ivy);
    var lunaHead = add(Fi.headCentre(), [1.08, 0.04, 0.4]);
    var lunaSpec = petByHead(pet('luna', {
      act: 'cuddle', t: 0.5, yaw: 0.25, tilt: [0.04, -0.16],
      pose: { sit: 0, legL: -0.75, legR: -0.5, legLZ: 0.05, armLZ: 2.3, armL: -0.45,
              armRZ: 0.75, armR: -1.05, eyes: 'happy', mouth: 'cat', blush: 1.0, skirt: 0.25,
              bob: 0, float: 0 },
      headRoll: -0.22, lookLimit: 1.0
    }), lunaHead);
    var lw = lunaSpec.waist;
    ivy.armL = { target: add(lw, [0.62, -0.05, -0.25]) };
    ivy.armR = { target: add(lw, [-0.15, -0.3, 0.55]) };
    specs.ivy = ivy;

    // ------------------------------------------------ Kai runs in from the left, hand in hand with Fern
    var kai = player('kai', { at: [-9.7, 0.32, 1.2], yaw: 0.88, lean: [0.24, -0.05],
                              chest: [-0.32, 0.04, -0.05], lookLimit: 1.15, legs: [-0.82, 0.72] });
    var Fk = avatarFrame(kai);
    kai.armR = { target: add(Fk.shoulder(-1), apply(Fk.Rb, [-0.25, -0.75, 1.85])) };
    kai.armL = { swing: 0.75, roll: 0.25 };
    specs.kai = kai;

    // ------------------------------------------------ Max lounging on his side in front
    // lying on his right side along the paving, head propped on his arm
    var lounge = mul(rot(0.42), axisAngle(norm(sub(LOOK, [5, 1.5, 3.0])), Math.PI / 2 - 0.06));
    var max = player('max', { at: [7.05, 1.62, 1.55], yaw: 0.05, tip: lounge, lookUp: 0.42,
                              lookLimit: 1.2, chest: [0, 0.05, 0.0], head: [0, 0, 0],
                              legs: [-0.62, 0.12], stance: { legRoll: 0.0 },
                              armR: { swing: Math.PI - 0.12, roll: -0.08 },
                              armL: { swing: -0.18, roll: 0.22 } });
    specs.max = max;

    // ------------------------------------------------ build the players
    Object.keys(specs).forEach(function (k) { cast[k] = buildAvatar(specs[k]); });

    // ------------------------------------------------ and their pets
    // Mochi, up on Lily's shoulders, cheering with her
    cast.mochi = buildPet(pet('mochi', {
      act: 'cheer', t: 0.25, waist: Fl.upperWorld([0.0, 5.62, -0.32]), R: mul(Fl.Rbc, rot(0, 0.06, 0)),
      pose: { armLZ: 2.25, armRZ: 2.15, armL: -0.35, armR: -0.3, legL: -0.75, legR: -0.7,
              legLZ: 0.85, legRZ: 0.85, skirt: 0.6, earL: 1.2, earR: 0.95, perk: 1.25,
              eyes: 'love', mouth: 'open', blush: 1.0, swayX: 0.1, lean: 0, bob: 0, roll: 0.06 },
      lookLimit: 1.3, headRoll: 0.08
    }));

    // Ember, leaping to meet Leo's hand
    cast.ember = buildPet(pet('ember', {
      act: 'jump', t: 0.2, yaw: 0.6, tilt: [0.05, 0.2], hand: { side: 1, to: five },
      pose: { armLZ: 2.55, armL: -0.35, armRZ: 1.2, armR: 0.25, legL: 0.5, legR: -0.85,
              skirt: 0.95, flame: 1.8, eyes: 'spark', mouth: 'fang', blush: 0.6, lean: 0.05 },
      headRoll: 0.12
    }));

    // Luna, hugged up to Ivy's cheek
    cast.luna = buildPet(lunaSpec);

    // Pixel, looping round Nova on her jet boots
    cast.pixel = buildPet(pet('pixel', {
      act: 'float_spin', t: 0.2, at: [5.6, 5.55, 0.2], yaw: -0.75, tilt: [0.22, 0.5],
      pose: { jet: 1, armLZ: 2.35, armL: -0.4, armRZ: 1.45, armR: 0.3, legL: 0.4, legR: -0.2,
              skirt: 0.8, eyes: 'spark', mouth: 'tongue', blush: 0.5, spin: 0, swayX: -0.3 },
      headRoll: 0.15
    }));

    // Fern, running in beside Kai with her hand in his
    cast.fern = buildPet(pet('fern', {
      act: 'run', t: 0.62, yaw: 1.05, tilt: [0.1, 0.02], hand: { side: -1, to: cast.kai.hand(-1, 1.02) },
      pose: { armRZ: 0.25, armR: 1.35, armLZ: 0.4, armL: -0.7, legL: -0.8, legR: 0.65, twist: -0.25,
              eyes: 'spark', mouth: 'open', blush: 0.8, skirt: 0.6, bob: 0.22 },
      lookLimit: 1.3, headRoll: -0.1
    }));

    // Oreo sitting up on Max's hip, waving
    var hip = cast.max.frame.lowerWorld([1.05, 1.95, 0.05]);
    cast.oreo = buildPet(pet('oreo', {
      act: 'wave', t: 0.3, at: add(hip, [0, 0.28, 0]), yaw: -0.15,
      pose: { sit: 1, armLZ: 2.5, armRZ: 0.9, armL: -0.3, armR: -0.8, legL: -1.2, legR: -1.0,
              eyes: 'happy', mouth: 'grin', blush: 0.6, skirt: 0.3, roll: 0.1, bob: 0 },
      headRoll: 0.18
    }));

    Object.keys(cast).forEach(function (k) {
      cast[k].forEach(function (q) { q.owner = k; parts.push(q); });
    });

    cast.heads = [];
    Object.keys(cast).forEach(function (k) {
      if (cast[k].headCentre) cast.heads.push({ name: k, at: cast[k].headCentre, r: cast[k].frame ? 1.3 : 0.95 });
    });
    cast.five = five;
    cast.specs = specs;
    return cast;
  }

  /* Which faces something else covers: rays from the lens to points across
     each face, tested against every part's bounding sphere. */
  function faceCheck(parts, heads, say) {
    heads.forEach(function (h) {
      var d = sub(h.at, CAM.eye), dist = Math.hypot(d[0], d[1], d[2]);
      var right = norm(cross(d, [0, 1, 0])), up = norm(cross(right, d));
      var pts = [[0, 0], [0.45, 0], [-0.45, 0], [0, 0.4], [0, -0.35]];
      var hits = {};
      pts.forEach(function (o) {
        var target = add(add(h.at, scale(right, o[0] * h.r)), scale(up, o[1] * h.r));
        var dir = norm(sub(target, CAM.eye)), len = Math.hypot.apply(null, sub(target, CAM.eye));
        parts.forEach(function (q) {
          if (q.owner === h.name) return;
          if (!q.owner && q.noShadow) return;
          var rad = Math.max(q.s[0], q.s[1], q.s[2]) * 0.42;
          if (rad > 6) return;
          var w = sub(q.p, CAM.eye), t = dot3(w, dir);
          if (t < 1 || t > len - 0.7) return;
          var c = sub(w, scale(dir, t));
          if (Math.hypot(c[0], c[1], c[2]) < rad) hits[q.owner || 'set'] = (hits[q.owner || 'set'] || 0) + 1;
        });
      });
      var names = Object.keys(hits).filter(function (k) { return k !== h.name; });
      if (names.length) say('face ' + h.name + ' covered by ' + names.map(function (k) { return k + 'x' + hits[k]; }).join(' '));
    });
  }

  // ================================================================ the town
  /* Everybody else on Pet Day, out of focus behind the friends: dancing,
     queuing for treats, sitting on the fountain, walking their pets, waving
     from a balcony, taking a photo of the photo. */
  var CROWD_LOOKS = [
    { body: 'female', face: 'face_smile', hair: 'hair_ponytail', shirt: 'shirt_tee_red', pants: 'pants_jeans' },
    { body: 'male', face: 'face_grin', hair: 'hair_spikes', shirt: 'shirt_hoodie_blue', pants: 'pants_cargo' },
    { body: 'male', face: 'face_smile', hat: 'hat_bucket', shirt: 'shirt_hawaiian', pants: 'pants_shorts' },
    { body: 'female', face: 'face_wink', hair: 'hair_long', shirt: 'shirt_sp25_aran_jumper', pants: 'pants_jeans' },
    { body: 'male', face: 'face_grin', hair: 'hair_flattop', shirt: 'shirt_stripes', pants: 'pants_jl23_jorts' },
    { body: 'female', face: 'face_smile', hair: 'hair_bob', shirt: 'shirt_hw26_harvest_flannel', pants: 'pants_cargo' },
    { body: 'male', face: 'face_smile', hat: 'hat_beanie', shirt: 'shirt_xm22_fair_isle', pants: 'pants_jeans' },
    { body: 'female', face: 'face_xm22_rosy_cheeks', hair: 'hair_buns', shirt: 'shirt_ea22_hunt_marshal',
      pants: 'pants_ea22_zigzag_dungarees' },
    { body: 'male', face: 'face_grin', hat: 'hat_propeller', shirt: 'shirt_tee_red', pants: 'pants_shorts' },
    { body: 'female', face: 'face_smile', hair: 'hair_waves', shirt: 'shirt_hw23_coven_robe', pants: 'pants_jeans' },
    { body: 'female', face: 'face_wink', hat: 'hat_ea22_flower_crown', hair: 'hair_long',
      shirt: 'shirt_ea23_carrot_jumper', pants: 'pants_jl22_star_shorts' },
    { body: 'male', face: 'face_smile', hat: 'hat_party', shirt: 'shirt_jl23_bbq_apron', pants: 'pants_jeans' },
    { body: 'male', face: 'face_grin', hair: 'hair_afro', shirt: 'shirt_ea24_hatchery_flannel', pants: 'pants_jeans' },
    { body: 'female', face: 'face_smile', hat: 'hat_cowboy', hair: 'hair_ponytail',
      shirt: 'shirt_xm24_conductor_coat', pants: 'pants_cargo' },
    { body: 'male', face: 'face_smile', hat: 'hat_headphones', hair: 'hair_crop', shirt: 'shirt_soldier',
      pants: 'pants_camo' },
    { body: 'female', face: 'face_grin', hair: 'hair_bunches', shirt: 'shirt_hoodie_blue', pants: 'pants_shorts' }
  ];
  function townsperson(parts, look, spec) {
    var L = CROWD_LOOKS[look % CROWD_LOOKS.length], items = {};
    ['face', 'hair', 'hat', 'shirt', 'pants'].forEach(function (slot) { if (L[slot]) items[slot] = item(L[slot]); });
    if (items.pants && items.pants.data && items.pants.data.skin) items.pants.data.skin = SKIN;
    var s = { body: L.body, items: items };
    for (var k in spec) s[k] = spec[k];
    var built = buildAvatar(s);
    built.forEach(function (p) { p.layer = 0; p.rim = 0.5; parts.push(p); });
    return built;
  }
  function townPet(parts, spec) {
    var built = buildPet(spec);
    built.forEach(function (p) { p.layer = 0; p.rim = 0.5; parts.push(p); });
    return built;
  }

  function crowd(parts, r) {
    var UP = function (side, x, y, z) { return { swing: Math.PI - 0.25, roll: side * 0.35 }; };
    // the dance floor: three friends dancing by the speakers
    townsperson(parts, 7, { at: [2.0, 0.22, -34.5], yaw: 0.3, legs: [-0.3, 0.25], lean: [0, 0.1],
                            armR: { swing: Math.PI - 0.3, roll: -0.4 }, armL: { swing: -0.4, roll: 0.9 } });
    townsperson(parts, 2, { at: [5.4, 0.55, -33.6], yaw: -0.4, legs: [-0.5, 0.4],
                            armR: UP(-1), armL: UP(1) });
    townsperson(parts, 10, { at: [8.2, 0.22, -37.2], yaw: -0.8, lean: [0, -0.12], legs: [0.2, -0.2],
                             armR: { swing: -1.2, roll: -0.3 }, armL: { swing: Math.PI - 0.4, roll: 0.5 } });
    // waving from the toy shop's balcony
    townsperson(parts, 3, { at: [12.6, 5.5, -47.0], yaw: 0.15, armR: { swing: Math.PI - 0.2, roll: -0.5 } });
    // queuing for treats
    townsperson(parts, 0, { at: [27.0, 0, -29.8], yaw: Math.PI - 0.6, armR: { swing: -0.6, roll: 0 } });
    townsperson(parts, 12, { at: [29.2, 0, -28.4], yaw: Math.PI - 0.35 });
    townPet(parts, { species: 'ember', act: 'beg', t: 0.4, at: [28.0, 0, -27.6], yaw: Math.PI - 0.5,
                     colors: { hair: '#ff7ab8' } });
    // sitting on the fountain's rim, dangling their feet
    townsperson(parts, 5, { at: [-12.6, 0.48, -22.9], yaw: 0.25, legs: [-0.95, -0.7] });
    townsperson(parts, 11, { at: [-5.7, 0.48, -22.7], yaw: -0.3, legs: [-0.8, -1.05],
                             armL: { swing: Math.PI - 0.3, roll: 0.5 } });
    townPet(parts, { species: 'mochi', act: 'sit', t: 0.5, at: [-9.2, 1.9, -22.5], yaw: 0.1,
                     colors: { hair: '#b9a6ff', outfit: '#efe6ff' } });
    // out for a walk with their pets
    townsperson(parts, 1, { at: [-2.4, 0, -21.0], yaw: 1.35, legs: [-0.4, 0.35],
                            armR: { swing: 0.35, roll: 0 }, armL: { swing: -0.4, roll: 0 } });
    townPet(parts, { species: 'fern', act: 'skip', t: 0.3, at: [-0.4, 0, -20.2], yaw: 1.35,
                     colors: { hair: '#ffb347', outfit: '#3a7bd5' } });
    townsperson(parts, 13, { at: [11.6, 0, -16.5], yaw: -1.7, legs: [0.35, -0.4],
                             armR: { swing: -0.3, roll: 0 }, armL: { swing: 0.3, roll: 0 } });
    townPet(parts, { species: 'luna', act: 'float', t: 0.6, at: [9.9, 0, -15.8], yaw: -1.7 });
    // at the lemonade stand
    townsperson(parts, 4, { at: [14.9, 0, -28.7], yaw: -0.25 });
    townsperson(parts, 9, { at: [14.3, 0, -24.4], yaw: Math.PI - 0.2, armR: { swing: -1.0, roll: 0 } });
    // taking a picture of the picture
    townsperson(parts, 15, { at: [-1.2, 0, -14.5], yaw: 0.05, armR: { swing: -1.45, roll: 0.25 },
                             armL: { swing: -1.45, roll: -0.25 } });
    // by the pet shop with a bunch of balloons
    townsperson(parts, 8, { at: [-33, 0, -41], yaw: 0.4, armR: { swing: Math.PI - 0.15, roll: -0.15 } });
    balloonBunch(parts, [-34.2, 6.6, -41], 5, 2.6, r, 1.2);
    // at the café's tables
    townsperson(parts, 6, { at: [-17.0, 1.45 - 1.42, -18.0], yaw: 0.7, legs: [-1.0, -1.1] });
    townsperson(parts, 14, { at: [-15.3, 1.45 - 1.42, -21.1], yaw: -0.4, legs: [-1.1, -0.9],
                             armR: { swing: -1.1, roll: 0 } });
    // nearer in, between the friends: a wave, a balloon, a dog-walker, a pair chatting
    townsperson(parts, 14, { at: [4.4, 0, -11.5], yaw: -0.2, armR: { swing: Math.PI - 0.3, roll: -0.45 },
                             armL: { swing: Math.PI - 0.3, roll: 0.45 } });
    townsperson(parts, 3, { at: [-2.6, 0, -10.5], yaw: 0.5, armR: { swing: -0.9, roll: -0.2 } });
    balloonBunch(parts, [-3.5, 3.6, -9.6], 1, 3.2, r, 0.2);
    townsperson(parts, 0, { at: [12.2, 0, -12.5], yaw: -0.9, legs: [0.3, -0.35] });
    townPet(parts, { species: 'fern', act: 'walk', t: 0.4, at: [10.6, 0, -11.6], yaw: -0.9,
                     colors: { hair: '#ff8fb8', outfit: '#ffffff' } });
    townsperson(parts, 7, { at: [-12.5, 0, -9.0], yaw: 1.2 });
    townsperson(parts, 12, { at: [-10.6, 0, -8.2], yaw: -1.9 });
    // pets at play in the square
    townPet(parts, { species: 'pixel', act: 'hop', t: 0.2, at: [-7.5, 0.4, -12.5], yaw: 0.9, colors: { hair: '#ff5ab0' } });
    townPet(parts, { species: 'mochi', act: 'run', t: 0.3, at: [4.0, 0, -18.5], yaw: -1.2 });
    putBall(parts, [2.6, 0.45, -18.0]);
  }
  function putBall(parts, at) {
    parts.push({ t: 'sph', p: at, s: [0.9, 0.9, 0.9], c: '#ff5c93' });
    parts.push({ t: 'torus', p: at, s: [0.93, 0.7, 0.93], c: '#ffffff' });
  }

  // ================================================================ life
  var CONFETTI = ['#ff4f86', '#3fa9ff', '#7ed957', '#b48cf0', '#ff8a3d', '#4fe0c0', '#ffffff', '#ff6bd5'];
  /* Hearts rising from a pet who is very happy, the way the game shows it. */
  function hearts(parts, from, n, spread, k) {
    k = k || 1;
    for (var i = 0; i < n; i++) {
      var s = (0.46 - i * 0.07) * k;
      parts.push({ t: 'heart', p: add(from, [Math.sin(i * 2.1) * spread, (0.5 + i * 0.66) * k, 0.2 + i * 0.05]),
                   s: [s, s * 0.92, s * 0.32], c: i % 2 ? '#ff86b6' : '#ff4f86',
                   r: [0, -0.25 + i * 0.3, Math.sin(i * 1.7) * 0.3], m: 'neon', noShadow: 1, layer: 1 });
    }
  }
  /* A burst of sparkles: a high five landing. */
  function sparkles(parts, at, n, radius, colour) {
    for (var i = 0; i < n; i++) {
      var a = i / n * Math.PI * 2 + 0.3, rr = radius * (0.75 + (i % 3) * 0.18);
      var k = 0.42 - (i % 3) * 0.09;
      parts.push({ t: 'sparkle', p: add(at, [Math.cos(a) * rr, Math.sin(a) * rr * 0.85, 0.3]),
                   s: [k, k, 0.06], c: colour || '#fff3b0', r: [0, 0, a], m: 'neon', noShadow: 1, layer: 1 });
    }
    parts.push({ t: 'star', p: add(at, [0, 0, 0.35]), s: [0.75, 0.75, 0.12], c: '#fffbe0', m: 'neon',
                 noShadow: 1, layer: 1 });
  }
  /* One piece of confetti. */
  function confetto(parts, at, r, k, layer) {
    var col = CONFETTI[Math.floor(r() * CONFETTI.length)];
    var shape = r();
    var p = { t: shape < 0.75 ? 'box' : (shape < 0.9 ? 'star' : 'heart'), p: at,
              s: shape < 0.75 ? [0.2 * k, 0.32 * k, 0.025] : [0.32 * k, 0.32 * k, 0.06], c: col,
              r: [r() * 6.28, r() * 6.28, r() * 6.28], noShadow: 1, m: 'bright' };
    if (layer) p.layer = layer;
    parts.push(p);
  }
  /* A curl of streamer: a ribbon twisting along a path. */
  function streamer(parts, from, dir, len, r, col) {
    var side = norm(cross(dir, [0, 0, 1]));
    var up2 = norm(cross(side, dir));
    var prev = from, n = 26, ph = r() * 6.28;
    for (var i = 1; i <= n; i++) {
      var t = i / n;
      var q = add(add(from, scale(dir, len * t)),
                  add(scale(side, Math.sin(ph + t * 11) * 0.35 * t), scale(up2, Math.cos(ph + t * 11) * 0.35 * t - t * t * 1.2)));
      var seg = sub(q, prev), sl = Math.hypot(seg[0], seg[1], seg[2]);
      parts.push({ t: 'box', p: scale(add(q, prev), 0.5), s: [0.16, 0.025, sl + 0.02], c: col,
                   r: [-Math.asin(seg[1] / sl), Math.atan2(seg[0], seg[2]), ph + t * 11], noShadow: 1, layer: 1 });
      prev = q;
    }
  }
  /* A trail of light: glowing beads along a path, thinning and fading. */
  function lightTrail(parts, pts, col, size, glowCol) {
    // resampled finely enough that the beads run together into one ribbon of light
    var fine = [];
    for (var j = 0; j < pts.length - 1; j++) {
      var seg = sub(pts[j + 1], pts[j]), len = Math.hypot(seg[0], seg[1], seg[2]);
      var m = Math.max(1, Math.ceil(len / (size * 0.3)));
      for (var s = 0; s < m; s++) fine.push(add(pts[j], scale(seg, s / m)));
    }
    pts = fine;
    var n = pts.length;
    for (var i = 0; i < n; i++) {
      var t = i / (n - 1);
      var sz = size * (1 - t * 0.78);
      parts.push({ t: 'sph', p: pts[i], s: [sz, sz, sz], c: (i % 9 < 2) ? (glowCol || '#ffffff') : col, m: 'neon',
                   noShadow: 1, layer: 1, rim: 0 });
    }
  }
  /* A music note: head, stem and flag. */
  function note(parts, at, k, col, tilt) {
    var R = rot(0, 0, tilt);
    function put(t, off, s, extra) {
      var q = { t: t, p: add(at, apply(R, scale(off, k))), s: scale(s, k), c: col, r: matrixEuler(mul(R, rot(0, 0, extra || 0))),
                noShadow: 1, layer: 1 };
      parts.push(q);
    }
    put('sph', [0, 0, 0], [0.5, 0.38, 0.18], 0.35);
    put('box', [0.21, 0.5, 0], [0.08, 1.0, 0.08]);
    put('box', [0.36, 0.9, 0], [0.34, 0.12, 0.08], -0.5);
  }

  function atmosphere(parts, r, cast) {
    var i;
    // ---- the confetti popper goes off: a cone of confetti and streamers
    var g = cast.leo.grip;
    if (g) {
      var it = ITEMS[cast.specs.leo.hold.id], zmax = 0;
      it.data.parts.forEach(function (q) { zmax = Math.max(zmax, q.p[2] + q.s[2] / 2); });
      var muzzle = add(g.base, apply(g.G, [0, 0, zmax]));
      var dir = norm(apply(g.G, [0, 0, 1]));
      var side = norm(cross(dir, [0, 0, 1])), up2 = norm(cross(side, dir));
      for (i = 0; i < 150; i++) {
        var d = 0.4 + Math.pow(r(), 0.7) * 8.5, spread = 0.12 + d * 0.16;
        var a = r() * 6.28, rr = Math.sqrt(r()) * spread * d * 0.55;
        var q = add(add(muzzle, scale(dir, d)), add(scale(side, Math.cos(a) * rr), scale(up2, Math.sin(a) * rr)));
        q[1] -= d * d * 0.03;
        confetto(parts, q, r, 0.9 + r() * 0.4, 1);
      }
      for (i = 0; i < 7; i++) {
        var sd = norm(add(dir, add(scale(side, (r() - 0.5) * 0.9), scale(up2, (r() - 0.5) * 0.9))));
        streamer(parts, add(muzzle, scale(sd, 0.3)), sd, 3.5 + r() * 2.5, r, CONFETTI[i % CONFETTI.length]);
      }
      sparkles(parts, add(muzzle, scale(dir, 0.5)), 6, 0.55, '#ffffff');
    }
    // ---- the high five lands
    sparkles(parts, cast.five, 9, 0.85, '#fff3b0');
    // ---- hearts: Mochi up on Lily's shoulders, Luna in Ivy's arms
    hearts(parts, add(cast.mochi.headCentre, [0.75, 0.35, 0.1]), 3, 0.3, 0.9);
    hearts(parts, add(cast.luna.headCentre, [0.3, 0.75, 0.2]), 3, 0.35, 0.95);
    hearts(parts, add(cast.oreo.headCentre, [-0.5, 0.6, 0.2]), 2, 0.25, 0.75);
    // ---- Nova's glow sticks trace rings of light round her as she spins
    var nf = cast.nova.frame, hand = cast.nova.hand(1, 1.1);
    var axisC = add(nf.at, [0, hand[1] - nf.at[1], 0]);
    var rel = sub(hand, axisC), rad = Math.hypot(rel[0], rel[2]), a0 = Math.atan2(rel[2], rel[0]);
    [[ '#4ff2ff', 0, 1.0 ], [ '#ff4fd8', -0.45, 0.85 ]].forEach(function (tr) {
      var pts = [];
      for (var k = 0; k < 70; k++) {
        var t = k / 69, ang = a0 - t * 4.4;
        var rr2 = rad * (1 - t * 0.15) * tr[2];
        pts.push([axisC[0] + Math.cos(ang) * rr2, hand[1] + tr[1] - t * 1.6 + Math.sin(t * 6) * 0.15,
                  axisC[2] + Math.sin(ang) * rr2]);
      }
      lightTrail(parts, pts, tr[0], 0.3);
    });
    // ---- Pixel's jet trail, looping in from round Nova
    var pa = cast.pixel.at, pts2 = [];
    for (i = 0; i < 80; i++) {
      var t2 = i / 79, ang2 = Math.PI * 0.9 - t2 * 5.2;
      var c2 = [nf.at[0] - 0.4, 5.0 - t2 * 1.4, nf.at[2] + 0.2];
      var rr3 = 2.4 + t2 * 0.6;
      var p2 = [c2[0] + Math.cos(ang2) * rr3, c2[1] + Math.sin(ang2) * rr3 * 0.45, c2[2] + Math.sin(ang2) * 1.6];
      if (i === 0) { var off = sub(add(pa, [0.1, 0.2, 0]), p2); }
      pts2.push(add(p2, scale(off, 1 - t2)));
    }
    lightTrail(parts, pts2, '#7ff8ff', 0.36, '#ffffff');
    // ---- music from Max's boombox
    var bx = [2.15, 3.1, -0.15];
    [[0.2, 0.9, 0.0, '#ff4fd8'], [-0.5, 1.9, 0.2, '#3fa9ff'], [0.4, 3.0, 0.1, '#7ed957'], [-0.2, 4.1, 0.3, '#ff8a3d']]
      .forEach(function (n, k) { note(parts, add(bx, [n[0], n[1], n[2]]), 0.8 - k * 0.06, n[3], (k % 2 ? 0.25 : -0.2)); });
    // ---- dust where the running feet strike
    var kf = cast.kai.frame.at, ff = cast.fern.at;
    [kf, ff].forEach(function (f, k) {
      for (var j = 0; j < 7; j++) {
        var s = (0.28 + r() * 0.3) * (k ? 0.7 : 1);
        parts.push({ t: 'sph', p: add([f[0] - 0.8, 0, f[2]], [(r() - 0.5) * 1.4, 0.15 + r() * 0.4, (r() - 0.5) * 1.0]),
                     s: [s, s * 0.8, s], c: '#f4f1ea', a: 0.55, noShadow: 1 });
      }
    });
    // ---- confetti in the air everywhere, and settled on the paving
    var heads = cast.heads;
    var start = parts.length;
    for (i = 0; i < 210; i++) {
      var x = -15 + r() * 31, y = 0.6 + r() * 13, z = -14 + r() * 24;
      confetto(parts, [x, y, z], r, 1.0, 0);
    }
    for (i = 0; i < 16; i++) {
      var zz = 8 + r() * 6, before = parts.length;
      confetto(parts, [-10 + r() * 21, 1.5 + r() * 9, zz], r, 1.4, 0);
      if (parts[before].c === '#ffffff') parts[before].c = '#ff6bd5';
    }
    var kept = parts.slice(start).filter(function (p) {
      return !heads.some(function (h) {
        var d3 = sub(p.p, CAM.eye), e = sub(h.at, CAM.eye);
        var t3 = dot3(e, d3) / dot3(d3, d3);
        if (t3 < 0.8) return false;
        var qq = add(CAM.eye, scale(d3, t3));
        return Math.hypot(qq[0] - h.at[0], qq[1] - h.at[1], qq[2] - h.at[2]) < h.r * 1.15;
      });
    });
    parts.length = start;
    kept.forEach(function (p) { parts.push(p); });
    for (i = 0; i < 120; i++) {
      var gx = -13 + r() * 27, gz = -6 + r() * 15;
      parts.push({ t: 'box', p: [gx, 0.02, gz], s: [0.22, 0.02, 0.32], c: CONFETTI[Math.floor(r() * CONFETTI.length)],
                   r: [0, r() * 6.28, 0], noShadow: 1, m: 'bright' });
    }
    // ---- a few balloons slipped away, drifting up over the square
    [[-3, 19, -22, '#ff4f86'], [11, 23, -30, '#3fa9ff'], [-15, 26, -40, '#b48cf0'], [4, 30, -60, '#4fe0c0']]
      .forEach(function (b) {
        parts.push({ t: 'balloon', p: [b[0], b[1], b[2]], s: [1.25, 1.5, 1.25], c: b[3], r: [0.2, b[0], 0.1] });
        line(parts, [b[0], b[1] - 0.75, b[2]], [b[0] + 0.4, b[1] - 3.2, b[2] + 0.2], '#f7f1e3', 0.03, 0.05);
      });
  }

  // ================================================================ lights
  var L = Studio.hexLinear;
  /* A bright, clear afternoon: a deep blue overhead fading to a pale
     horizon, white clouds, the sun high behind the camera's left shoulder. */
  var SUN_DIR = norm([-0.47, 0.74, 0.50]);
  var KICK_DIR = norm([0.62, 0.40, -0.68]);
  function sky() {
    return {
      top: L('#163f9c'), mid: L('#2f72c8'), horizon: L('#7fa6d6'), glow: L('#ffe9c2'),
      sunDir: SUN_DIR, sunColor: [5.0, 4.8, 4.4], clouds: 0.4,
      cloudLit: L('#dfe8f4'), cloudShade: L('#8ea4c4')
    };
  }
  /* The light a bright day's sky throws -- kept apart from the deeper blue the
     picture shows behind the heads, so the cast is lit as brightly as ever. */
  function lightSky() {
    return { top: L('#2f7fe6'), mid: L('#79bdf7'), horizon: L('#d9efff'), glow: L('#fff4d6'), sunDir: SUN_DIR };
  }
  function smooth(a, b, x) { var t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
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
  /* The light the sky throws, as against the colour it is: the same dome,
     but mostly white -- a blue fill on #ffdd45 skin turns it olive, and
     that is the one thing this picture must never do. */
  function skyLight(s, keep) {
    var col = skyColour(s);
    return function (d) {
      var c = col(d), l = c[0] * 0.3 + c[1] * 0.55 + c[2] * 0.15;
      return [l + (c[0] - l) * keep, l + (c[1] - l) * keep, l + (c[2] - l) * keep];
    };
  }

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

  /* Where a point lands in the frame, in pixels (for checking the layout). */
  function project(cam, p, W, H) {
    var Mx = GLX.mat;
    var view = Mx.lookAt(new Float32Array(16), cam.eye, cam.target, [0, 1, 0]);
    var proj = Mx.perspective(new Float32Array(16), cam.fov * Math.PI / 180, W / H, 0.5, 2000);
    if (cam.shiftY) proj[9] += cam.shiftY;
    if (cam.shiftX) proj[8] += cam.shiftX;
    var vp = Mx.multiply(new Float32Array(16), proj, view);
    var v = [0, 0, 0, 0];
    for (var row = 0; row < 4; row++) v[row] = vp[row] * p[0] + vp[4 + row] * p[1] + vp[8 + row] * p[2] + vp[12 + row];
    return [Math.round((v[0] / v[3] * 0.5 + 0.5) * W), Math.round((1 - (v[1] / v[3] * 0.5 + 0.5)) * H)];
  }

  function studioFloor(parts) {
    parts.push({ t: 'box', p: [0, -0.5, 0], s: [80, 1, 60], c: '#c9ced6', st: 1 });
  }

  global.renderScene = function (opts) {
    var lines = [];
    function say(m) { lines.push(m); console.log(m); }
    var atlasK = opts.preview ? 2 : 4;
    hiresAtlas(atlasK);
    var parts = [];
    var r = mulberry(20261214);
    var cast = null;
    if (opts.debug === 'lookbook') {
      studioFloor(parts);
      lookbook(parts);
    } else {
      buildSet(parts, r);
      cast = buildCast(parts, say);
      crowd(parts, mulberry(77031));
      atmosphere(parts, r, cast);
      cast.heads.forEach(function (h) {
        say('head ' + h.name + ' -> ' + project(CAM, h.at, opts.width, opts.height).join(','));
      });
      faceCheck(parts, cast.heads, say);
    }
    parts.forEach(function (p) { if (p.dec && !p.decSlot) p.decSlot = Textures.decal(p.dec); });

    var studio = new Studio({ width: opts.width, height: opts.height,
                              supersample: opts.supersample, log: say });
    studio.prepareMeshes();
    studio.setParts(parts);
    studio.uploadAtlas();
    var s = sky();
    var q = opts.quality;
    var lights = Studio.lightRig({
      seed: 11,
      sun: { dir: s.sunDir, spread: 0.03, samples: Math.max(6, Math.round(26 * q)),
             radiance: [1.42, 1.37, 1.27], wrap: 0.0 },
      key: { dir: KICK_DIR, spread: 0.12, samples: Math.max(4, Math.round(12 * q)),
             radiance: [0.95, 0.92, 0.88], far: true, world: 0.22 },
      sky: { samples: Math.max(24, Math.round(150 * q)), intensity: 0.42, color: skyLight(lightSky(), 0.38),
             far: true }
    });
    say('lights: ' + lights.length);
    var cam = { eye: CAM.eye, target: CAM.target, fov: CAM.fov, shiftY: CAM.shiftY };
    if (opts.debug === 'lookbook') cam = { eye: [0, 4.4, 26], target: [0, 3.2, 0], fov: 34 };
    if (opts.debug === 'top') cam = { eye: [0.6, 90, 6.0], target: [0.6, 0, -6], fov: 50 };
    if (opts.debug === 'left') cam = { eye: [-34, 7, 4], target: [0, 3, 1], fov: 38 };
    if (opts.debug === 'right') cam = { eye: [34, 7, 3], target: [0, 3, 1], fov: 38 };
    if (opts.debug === 'close') cam = { eye: [0.6, 4.6, 13], target: [0.6, 4.2, 1.5], fov: 52 };
    if (opts.debug === 'wide') cam = { eye: [0.6, 9, 40], target: [0.6, 6, -10], fov: 60 };
    var focus = 20.5;
    studio.render({
      camera: cam,
      shadow: { nearRes: opts.preview ? 2048 : 4096, farRes: opts.preview ? 1024 : 2048,
                near: { centre: [0.5, 4, 1.5], radius: 19, depth: 70 },
                far: { centre: [0, 6, -40], radius: 110, depth: 300 } },
      lights: lights,
      sky: s,
      bounce: [0.17, 0.16, 0.14],
      rim: { color: [1.0, 0.96, 0.9], dir: KICK_DIR, strength: 0.85 },
      fog: { color: L('#3f62a0'), start: 45, end: 650, max: 0.3 },
      key: { dir: KICK_DIR, color: [0.9, 0.88, 0.84] },
      ambient: [0.55, 0.57, 0.62],
      neon: 2.0,
      charLift: [0.10, 0.072, 0.035],
      worldLight: 0.72,
      worldSaturation: 0.4,
      worldSaturationRange: [17, 30],
      skySaturation: 0.66,
      dof: { focus: focus, aperture: opts.debug ? 0 : 13, maxCoc: opts.debug ? 0 : 13, nearKeep: 0.8 },
      bloom: { threshold: 1.15, strength: 0.2 },
      shafts: { strength: 0 },
      grade: { exposure: 1.0, vignette: 0.32, grain: 0.008, saturation: 1.1, contrast: 1.08,
               lift: [0.008, 0.008, 0.014], gain: [1.0, 0.99, 0.975] }
    });
    var c2 = document.createElement('canvas');
    c2.width = opts.width; c2.height = opts.height;
    c2.getContext('2d').drawImage(studio.canvas, 0, 0);
    return { png: c2.toDataURL('image/png'), width: opts.width, height: opts.height,
             report: lines.join('\n') };
  };
})(window);
