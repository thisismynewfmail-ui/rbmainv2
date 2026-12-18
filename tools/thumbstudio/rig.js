/* The thumbnail studio's posing rig.

   The game's own rig (Avatar.build, Pet.build) with posing on top of it --
   the rig the key art was posed with (image_out_mat), made general: a
   whole body that leans, tips and leaves the ground, a chest that bends at
   the waist, a head that turns to find what it is looking at and stays
   upright doing it, arms aimed at points in the world through the rig's own
   swing and roll, held items carried in either fist at any angle (a gun's
   barrel runs down the arm that aims it, a two-handed one is steadied by the
   other hand), and pets placed by their own bones.

   Everything a player wears or holds is a real item from the catalogue or a
   world's own kit (build/items.js), exactly as the game ships it; every
   player has the company's skin, #ffdd45. */
(function (global) {
  'use strict';

  var SKIN = '#ffdd45';
  var ITEMS = global.BH_ITEMS || {};
  function clone(o) { return JSON.parse(JSON.stringify(o)); }
  /* A catalogue item exactly as the game ships it (a copy, so nothing a
     builder does to it can leak between characters). */
  function item(id) {
    var src = ITEMS[id];
    if (!src) { console.log('! missing item ' + id); return null; }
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
        out[col * 3 + row] = a[row] * b[col * 3] + a[3 + row] * b[col * 3 + 1] + a[6 + row] * b[col * 3 + 2];
      }
    }
    return out;
  }
  function matrixEuler(m) {
    var sx = -m[7];
    if (sx > 0.999999 || sx < -0.999999) return [sx > 0 ? Math.PI / 2 : -Math.PI / 2, Math.atan2(-m[2], m[0]), 0];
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
  function len3(a) { return Math.hypot(a[0], a[1], a[2]); }
  function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  /* yaw, then pitch, then roll -- the renderer's own order */
  function rot(y, x, z) { return eulerMatrix([x || 0, y || 0, z || 0]); }
  function axisAngle(axis, angle) {
    var a = norm(axis), c = Math.cos(angle), s = Math.sin(angle), t = 1 - c;
    var x = a[0], y = a[1], z = a[2];
    return [t * x * x + c, t * x * y + s * z, t * x * z - s * y,
            t * x * y - s * z, t * y * y + c, t * y * z + s * x,
            t * x * z + s * y, t * y * z - s * x, t * z * z + c];
  }
  /* the yaw that faces from ``a`` to ``b`` (+z forward) */
  function yawTo(a, b) { return Math.atan2(b[0] - a[0], b[2] - a[2]); }

  /* A head's turn in the world: facing ``dir``, its own up as near ``up``
     as it can be, then tipped by ``roll``. */
  function facing(dir, roll, up) {
    var f = norm(dir);
    var left = cross(up ? norm(up) : [0, 1, 0], f);
    if (Math.hypot(left[0], left[1], left[2]) < 1e-4) left = cross([0, 0, 1], f);
    left = norm(left);
    var u = cross(f, left);
    var m = [left[0], left[1], left[2], u[0], u[1], u[2], f[0], f[1], f[2]];
    return roll ? mul(m, eulerMatrix([0, 0, roll])) : m;
  }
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
       items     {face, hair, hat, shirt, pants, belt, back}: item ids
       skin      (the company's #ffdd45 unless told otherwise)
       at        [x, y, z] of the feet before any lean
       yaw       turn of the whole body
       lean      [forward, sideways] of the whole body about the feet
       tip       a whole-body turn on top of that, as a matrix
       chest     [yaw, pitch, roll] bend at the waist
       head      [yaw, pitch, roll] on the neck -- added to the look
       look      a point to turn the face toward
       lookLimit how far the head turns from where the chest faces
       stance    extra pose fields (hipShift, hipRoll, legPinch, legRoll ...)
       legs      [left swing, right swing]  (negative: forward)
       armL/armR {target:[x,y,z]} in the world, or {swing, roll}
       hold      {id, side (-1 right, 1 left), turn (matrix), along}
       aim       a point the held item points at (sets the holding arm, and
                 for a long gun the other hand on the barrel)              */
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
    return {
      body: body, at: at, Rb: Rb, Rc: Rc, Rh: Rh, waist: waist, neck: neck,
      upperWorld: upperWorld, Rbc: mul(Rb, Rc), RbcT: transpose(mul(Rb, Rc)),
      shoulder: function (side) { return upperWorld([side * body.arm.x, body.arm.pivotY, 0]); },
      headCentre: function () { return upperWorld(add(neck, apply(Rh, [0, body.head.centre[1] - neck[1], 0]))); },
      headTop: function () {
        return upperWorld(add(neck, apply(Rh, [0, body.head.centre[1] - neck[1] + body.head.size[1] * 0.5, 0])));
      },
      armLength: body.arm.size[1]
    };
  }

  /* An arm's swing and roll (the rig's own, in the chest's frame) that point
     it from its shoulder at a world point. */
  function aimArm(F, side, target) {
    var d = apply(F.RbcT, norm(sub(target, F.shoulder(side))));
    return { swing: Math.atan2(-d[2], -d[1]), roll: Math.asin(clamp(d[0], -1, 1)) };
  }

  /* How far forward a held item reaches (its muzzle), in its own frame. */
  function reach(parts) {
    var best = null;
    (parts || []).forEach(function (q) {
      var z = q.p[2] + (q.s[2] || 0) * 0.5;
      if (!best || z > best[2]) best = [q.p[0], q.p[1], z];
    });
    return best || [0, 0, 1];
  }

  var LONG_GUNS = { use_shotgun: 1, use_rifle: 1, use_sniper: 1, use_rocket: 1, use_smg: 1,
                    use_jl26_long_rifle: 1, use_ny26_resolution_rifle: 1, use_ny26_party_horn: 1,
                    use_xm22_snowball_gatling: 1, pp_popper: 1, use_ny25_synth_laser: 1 };

  function buildAvatar(spec) {
    var skin = spec.skin || SKIN;
    var items = {};
    Object.keys(spec.items || {}).forEach(function (slot) {
      var id = spec.items[slot];
      if (!id) return;
      var it = typeof id === 'string' ? item(id) : id;
      if (it) items[slot] = it;
    });
    var desc = {
      body_type: spec.body || 'male',
      colors: { head: skin, left_arm: skin, right_arm: skin, torso: skin, hips: skin,
                left_leg: skin, right_leg: skin },
      items: items
    };
    var body = Avatar.body(desc);
    // a held item that aims: its arm straight down the line, and (a long
    // gun) the other hand forward on the barrel
    var hold = spec.hold ? Object.assign({ side: -1 }, spec.hold) : null;
    var F0 = avatarFrame(spec);
    if (hold && spec.aim) {
      var side = hold.side;
      var key = side < 0 ? 'armR' : 'armL';
      if (!spec[key]) spec[key] = { target: spec.aim };
      var other = side < 0 ? 'armL' : 'armR';
      if (!spec[other] && (LONG_GUNS[hold.id] || hold.twoHand)) {
        // the support hand: a point a little down the line, just under it
        var sh = F0.shoulder(side);
        var dir = norm(sub(spec.aim, sh));
        spec[other] = { target: add(add(sh, scale(dir, F0.armLength * 1.35 + 2)), [0, -0.35, 0]) };
      }
    }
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
    var parts = Avatar.build(desc, { position: [0, 0, 0], yaw: 0, pose: pose, time: spec.time || 0 });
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
    function armFrame(side) {
      var sw = side < 0 ? pose.armR : pose.armL, rl = side < 0 ? pose.armRZ : pose.armLZ;
      return mul(F.Rbc, mul(rot(0, sw, 0), rot(0, 0, rl)));
    }
    function hand(side, along) {
      var len = body.arm.size[1] * (along === undefined ? 1 : along);
      return add(F.shoulder(side), apply(armFrame(side), [0, -len, 0]));
    }
    // a held item: the rig's own grip (the item's +y out of the fist), carried
    // round by the arm -- so its +z runs on down the arm
    if (hold) {
      var it = ITEMS[hold.id];
      if (it && it.data && it.data.parts) {
        var G = mul(armFrame(hold.side), mul(rot(0, Math.PI / 2, 0), hold.turn || rot(0)));
        var base = hand(hold.side, hold.along === undefined ? 0.98 : hold.along);
        it.data.parts.forEach(function (piece) {
          var q = { t: piece.t || 'box', p: add(base, apply(G, piece.p)), s: piece.s.slice(), c: piece.c,
                    r: matrixEuler(mul(G, eulerMatrix(piece.r || [0, 0, 0]))), layer: 1 };
          if (piece.m) q.m = piece.m;
          if (piece.a !== undefined) q.a = piece.a;
          if (piece.decal) q.dec = piece.decal;
          if (piece.dw) q.dw = piece.dw;
          if (piece.glow) q.glow = piece.glow;
          parts.push(q);
        });
        var tip = reach(it.data.parts);
        parts.grip = { G: G, base: base };
        parts.muzzle = add(base, apply(G, add(tip, [0, 0, 0.15])));
        parts.muzzleDir = norm(apply(G, [0, 0, 1]));
      }
    }
    parts.name = spec.name;
    parts.frame = F;
    parts.pose = pose;
    parts.hand = hand;
    parts.headCentre = F.headCentre();
    parts.headTop = F.headTop();
    parts.at = F.at;
    parts.chestAt = F.upperWorld([0, body.arm.pivotY - 0.6, 0]);
    return parts;
  }

  // ================================================================ pets
  var PB = Pet.B;
  function petPose(spec) {
    var pose = Pet.act(spec.act || 'idle', spec.t || 0.5);
    var sp = Pet.species({ species: spec.species });
    if (sp.eyes && pose.eyes === 'open') pose.eyes = sp.eyes;
    if (sp.mouth && pose.mouth === 'smile') pose.mouth = sp.mouth;
    if (spec.pose) Object.keys(spec.pose).forEach(function (k) { pose[k] = spec.pose[k]; });
    return pose;
  }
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
                     [(pose.lean || 0) * 0.35 + lie * Math.PI * 0.5, pose.hipTwist || 0, (pose.roll || 0) * 0.4]);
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
    return { pose: pose, R: R, at: at, bones: bones, headCentre: add(neckW, apply(headR, [0, PB.headUp, 0])) };
  }
  /* One pet.  spec: species, items {hat, top, back, face, neck, pin}: item
     ids, colors, act, t, pose overrides, at, yaw, tilt [pitch, roll] or R,
     look: a point to turn her face toward. */
  function buildPet(spec) {
    var items = {};
    Object.keys(spec.items || {}).forEach(function (slot) {
      var id = spec.items[slot];
      var it = id && item(id);
      if (it) items[slot] = it;
    });
    var pet = { species: spec.species, items: items, tags: [] };
    if (spec.colors) pet.colors = spec.colors;
    var pl = petPlacement(spec);
    var parts = Pet.build(pet, { position: [0, 0, 0], yaw: 0, pose: pl.pose, time: spec.t || 0.5 });
    turn(parts, pl.R, [0, 0, 0], pl.at);
    parts.forEach(function (p) { p.layer = 1; });
    parts.at = pl.at;
    parts.headCentre = pl.headCentre;
    return parts;
  }

  global.Rig = {
    SKIN: SKIN, ITEMS: ITEMS, item: item, clone: clone,
    eulerMatrix: eulerMatrix, mul: mul, matrixEuler: matrixEuler, apply: apply, transpose: transpose,
    add: add, sub: sub, scale: scale, lerp3: lerp3, dot3: dot3, len3: len3, norm: norm, cross: cross,
    clamp: clamp, rot: rot, axisAngle: axisAngle, yawTo: yawTo, turn: turn,
    buildAvatar: buildAvatar, buildPet: buildPet, avatarFrame: avatarFrame, aimArm: aimArm, reach: reach,
    LONG_GUNS: LONG_GUNS
  };
})(window);
