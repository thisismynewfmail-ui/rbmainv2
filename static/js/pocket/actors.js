/* POCKET WORLDS -- actors: the player, other players, the crowd, the pet and
   the animals.

   PK.Puppet is the platform's avatar with joints.  Avatar.build
   (static/js/engine/avatar.js) makes the character once -- the same body,
   face, hat, hair, clothes, back item and badge as everywhere else on the
   site -- and the puppet keeps each piece in the space of the limb it
   belongs to, so the whole body can tumble, slide, hang, dance and squash
   for the price of eight small matrices a frame.  A hundred of them can
   conga at once.

     var a = new PK.Puppet(descriptor, {scale: 1});
     a.pos = [0, 0, 0]; a.yaw = 0;              // yaw 0 faces +z
     a.to('run'); a.speed = 24;                 // a pose that lasts (POSES)
     a.play('wave', 1.2);                       // a one-shot over the top
     a.squash(-0.3); a.face('shock', 0.8);
     a.hold(parts, {hand: 'R'});                // authored the way the
                                                // platform's held items are:
                                                // origin in the fist, +z ahead
     a.update(dt); a.draw(g);
     a.head(); a.hand('R'); a.chest();          // where they are in the world

   Turn it with a.pitch (nose down positive), a.roll and a.yaw; these add to
   whatever the pose does.  a.alpha fades it, a.ghost = '#7ad8ff' makes it a
   hologram in that colour, a.flash = 0..1 whitens it. */
(function (global) {
  'use strict';
  var PK = global.PK;
  var X = PK.xf, TAU = Math.PI * 2, PI = Math.PI;
  var sin = Math.sin, cos = Math.cos, abs = Math.abs;
  var rgb = PK.color.rgb;

  // ================================================================= poses
  /* y x z       the body moved          pitch roll spin  the body turned
     sq          squash (1 is none)      lean twist side  the trunk on the hips
     hipT hipR hipX  the pelvis          nod turn tilt    the head
     la ra       arms' swing: 0 hangs, -PI/2 straight ahead, -PI straight up
     lo ro       arms out to the side    lt rt            arms' own twist
     ll rl       legs' swing             llo rlo          legs out to the side */
  var KEYS = ['y', 'x', 'z', 'pitch', 'roll', 'spin', 'sq', 'lean', 'twist', 'side', 'hipT', 'hipR', 'hipX',
              'nod', 'turn', 'tilt', 'la', 'ra', 'lo', 'ro', 'lt', 'rt', 'll', 'rl', 'llo', 'rlo'];
  var UPPER = { lean: 1, twist: 1, side: 1, nod: 1, turn: 1, tilt: 1, la: 1, ra: 1, lo: 1, ro: 1, lt: 1, rt: 1 };
  function rest(p) {
    for (var i = 0; i < KEYS.length; i++) p[KEYS[i]] = 0;
    p.sq = 1; p.lo = p.ro = 0.07;
    return p;
  }

  /* Each is (p, t, a): the pose to fill in, seconds since it began, and the
     actor (a.phase is the stride, a.beat the music's beat, a.speed, a.seed) */
  var P = {
    idle: function (p, t, a) {
      var b = sin(t * 1.7 + a.seed);
      p.la = b * 0.04; p.ra = -b * 0.04; p.y = b * 0.02; p.lo = p.ro = 0.09;
      p.turn = sin(t * 0.55 + a.seed * 2) * 0.18; p.hipX = a.fem ? -0.03 + b * 0.01 : 0; p.hipR = a.fem ? 0.03 : 0;
    },
    ready: function (p, t) {      // on your toes, about to go
      var b = sin(t * 7);
      p.sq = 0.95 + b * 0.02; p.lean = 0.2; p.la = -0.7; p.ra = -0.7; p.lo = p.ro = 0.16; p.ll = -0.25; p.rl = 0.25; p.nod = -0.12;
    },
    walk: function (p, t, a) {
      var s = sin(a.phase), c = a.fem ? 0.62 : 0.85;
      p.ll = s * 0.6; p.rl = -s * 0.6; p.la = -s * 0.6 * c; p.ra = s * 0.6 * c; p.y = abs(s) * -0.05 + 0.05; p.lean = 0.05;
      p.twist = -s * 0.07; p.hipT = s * 0.07; p.hipR = a.fem ? s * 0.05 : 0; p.hipX = a.fem ? -s * 0.05 : 0;
    },
    run: function (p, t, a) {
      var s = sin(a.phase), c = cos(a.phase);
      p.ll = s * 0.95; p.rl = -s * 0.95; p.la = -s * 1.0 - 0.1; p.ra = s * 1.0 - 0.1; p.lo = p.ro = 0.12;
      p.y = abs(c) * 0.24; p.lean = 0.16; p.twist = -s * 0.16; p.hipT = s * 0.12; p.nod = -0.08; p.side = c * 0.03;
    },
    sprint: function (p, t, a) {  // arms trailing: too fast for them
      var s = sin(a.phase), c = cos(a.phase);
      p.ll = s * 1.1; p.rl = -s * 1.1; p.la = 0.95 + c * 0.08; p.ra = 0.95 - c * 0.08; p.lo = p.ro = 0.22;
      p.y = abs(c) * 0.2; p.lean = 0.42; p.nod = -0.34; p.hipT = s * 0.12;
    },
    sneak: function (p, t, a) {
      var s = sin(a.phase * 0.8);
      p.sq = 0.93; p.lean = 0.35; p.nod = -0.3; p.ll = s * 0.5; p.rl = -s * 0.5; p.la = -1.1 + s * 0.15; p.ra = -1.1 - s * 0.15; p.lo = p.ro = 0.1;
      p.turn = sin(t * 1.3) * 0.4;
    },
    skid: function (p, t) {
      var j = sin(t * 40) * 0.02;
      p.lean = -0.3; p.pitch = -0.18; p.ll = -0.75; p.rl = -0.35; p.la = p.ra = -0.9; p.lo = p.ro = 0.7 + j; p.sq = 0.95 + j;
    },
    jump: function (p) { p.la = -2.7; p.ra = -2.4; p.lo = p.ro = 0.22; p.ll = -0.75; p.rl = 0.45; p.lean = 0.08; p.nod = -0.15; },
    leap: function (p) { p.la = -1.9; p.ra = 0.9; p.lo = p.ro = 0.15; p.ll = -1.15; p.rl = 0.95; p.lean = 0.2; },
    fall: function (p, t) {
      var f = sin(t * 13) * 0.16;
      p.la = -2.2 + f; p.ra = -2.2 - f; p.lo = p.ro = 0.55; p.ll = 0.25 + f * 0.5; p.rl = -0.25 - f * 0.5; p.nod = 0.15;
    },
    land: function (p, t) { var k = Math.max(0, 1 - t / 0.2); p.sq = 1 - 0.2 * k; p.la = p.ra = -0.5 * k; p.lo = p.ro = 0.07 + 0.6 * k; p.lean = 0.22 * k; },
    flip: function (p, t, a) {    // one somersault every a.flipTime (0.5 s)
      p.pitch = (t / (a.flipTime || 0.5)) * TAU; p.ll = p.rl = -1.55; p.la = p.ra = -1.2; p.lean = 0.45; p.nod = 0.4;
    },
    twirl: function (p, t, a) { p.spin = (t / (a.flipTime || 0.5)) * TAU; p.la = p.ra = -2.9; p.lo = p.ro = 0.12; p.ll = -0.1; p.rl = 0.1; },
    ball: function (p, t, a) {    // rolled up; a.pitch or the roll does the rest
      p.ll = p.rl = -2.0; p.la = p.ra = -1.35; p.lean = 0.85; p.nod = 0.75; p.lo = p.ro = 0; p.pitch = a.rolling ? a.phase : 0; p.sq = 0.92;
    },
    slide: function (p, t) {
      p.pitch = -1.18; p.y = -1.85; p.z = 0.4; p.ll = -0.18; p.rl = 0.06; p.la = -0.5; p.ra = -2.5; p.lo = 0.5; p.ro = 0.35; p.nod = 0.75; p.roll = sin(t * 30) * 0.02;
    },
    duck: function (p) { p.sq = 0.68; p.lean = 0.5; p.nod = 0.35; p.la = p.ra = -2.7; p.lo = p.ro = -0.12; p.ll = -0.3; p.rl = 0.3; },
    fly: function (p, t) {        // arms ahead, like a poster
      p.pitch = 1.32; p.la = -PI + 0.05; p.ra = -PI + 0.05; p.lo = p.ro = 0.02; p.nod = -1.0; p.ll = sin(t * 7) * 0.06 + 0.05; p.rl = -sin(t * 7) * 0.06 + 0.05;
      p.roll = sin(t * 2.2) * 0.06;
    },
    glide: function (p, t) {      // arms out, lying on the air
      p.pitch = 1.2; p.la = p.ra = -0.2; p.lo = p.ro = 1.5 + sin(t * 3) * 0.06; p.nod = -0.85; p.ll = p.rl = 0.12; p.llo = p.rlo = 0.18;
    },
    skydive: function (p, t) {
      var f = sin(t * 17) * 0.05;
      p.pitch = 1.45; p.la = p.ra = -1.75 + f; p.lo = p.ro = 1.0; p.ll = p.rl = 0.65 - f; p.llo = p.rlo = 0.42; p.nod = -0.9;
    },
    plunge: function (p) { p.pitch = 3.0; p.la = p.ra = -PI; p.lo = p.ro = 0.02; p.nod = -0.2; },
    cannon: function (p, t) { p.pitch = 1.5; p.la = p.ra = 0.1; p.lo = p.ro = 0.02; p.nod = -1.2; p.spin = 0; p.roll = t * 9; },
    splat: function (p) { p.pitch = 1.5; p.y = -2.1; p.la = p.ra = -1.6; p.lo = p.ro = 1.1; p.llo = p.rlo = 0.5; p.nod = -0.4; },
    tumble: function (p, t) {
      p.pitch = t * 8; p.roll = sin(t * 5) * 0.6; p.la = -1.6 + sin(t * 19) * 1.2; p.ra = -1.6 + cos(t * 17) * 1.2; p.lo = 0.6; p.ro = 0.6;
      p.ll = sin(t * 15) * 0.9; p.rl = cos(t * 16) * 0.9;
    },
    hang: function (p, t, a) {    // two hands on something overhead
      var s = sin(t * 2.4 + a.seed) * 0.12;
      p.la = p.ra = -PI; p.lo = p.ro = -0.1; p.ll = 0.12 + s; p.rl = 0.12 - s; p.nod = -0.2;
    },
    swing: function (p, t, a) {   // one hand on a string; a.swing is its lean
      var s = a.swing || 0;
      p.ra = -PI; p.ro = 0.05; p.la = -0.6 - s * 0.8; p.lo = 0.55; p.ll = -0.35 - s * 0.9; p.rl = 0.25 - s * 0.7; p.nod = -0.25; p.twist = 0.2;
    },
    climb: function (p, t, a) {
      var s = sin(a.phase);
      p.la = -2.6 + s * 0.45; p.ra = -2.6 - s * 0.45; p.ll = -0.75 - s * 0.55; p.rl = -0.75 + s * 0.55; p.lean = 0.05; p.nod = -0.35; p.side = s * 0.06;
    },
    sit: function (p, t, a) {
      p.y = -1.55; p.ll = p.rl = -1.5; p.la = p.ra = -0.45; p.lo = p.ro = 0.06; p.nod = 0.05 + sin(t * 1.4 + a.seed) * 0.03; p.turn = sin(t * 0.5 + a.seed) * 0.25;
    },
    ride: function (p, t, a) {    // astride something, reins in hand
      p.ll = p.rl = -0.75; p.llo = p.rlo = 0.5; p.la = p.ra = -1.15; p.lo = p.ro = -0.1; p.lean = 0.12 + sin(a.phase) * 0.08; p.y = abs(sin(a.phase)) * 0.18;
    },
    drive: function (p, t, a) { p.y = -1.55; p.ll = p.rl = -1.4; p.la = -1.35 + (a.steer || 0) * 0.35; p.ra = -1.35 - (a.steer || 0) * 0.35; p.lo = p.ro = -0.12; p.side = (a.steer || 0) * -0.2; },
    push: function (p, t, a) { var s = sin(a.phase); p.lean = 0.5; p.la = p.ra = -1.75; p.lo = p.ro = -0.08; p.ll = s * 0.85 + 0.25; p.rl = -s * 0.85 + 0.25; p.nod = -0.35; },
    scrabble: function (p, t, a) {  // running on top of a ball
      var s = sin(a.phase * 1.5);
      p.ll = s * 0.9; p.rl = -s * 0.9; p.lean = 0.3; p.la = -0.4 + s * 0.9; p.ra = -0.4 - s * 0.9; p.lo = p.ro = 0.5; p.y = abs(cos(a.phase * 1.5)) * 0.18; p.nod = -0.2;
    },
    tray: function (p, t, a) {    // one hand up under a tray, walking
      var s = sin(a.phase), k = a.speed > 0.4 ? 1 : 0;
      p.ra = -2.55; p.ro = 0.42; p.la = -s * 0.5 * k; p.lo = 0.18; p.ll = s * 0.6 * k; p.rl = -s * 0.6 * k; p.y = abs(s) * 0.05 * k; p.lean = -0.04;
      p.side = (a.tilt || 0) * 0.5; p.nod = -0.18; p.tilt = -(a.tilt || 0) * 0.4;
    },
    lift: function (p, t, a) { var s = sin(a.phase), k = a.speed > 0.4 ? 1 : 0; p.la = p.ra = -PI + 0.15; p.lo = p.ro = 0.12; p.ll = s * 0.55 * k; p.rl = -s * 0.55 * k; p.lean = -0.06; p.nod = -0.2; },
    balance: function (p, t) {
      var s = sin(t * 4.2), c = cos(t * 3.1);
      p.la = p.ra = 0; p.lo = 1.35 + s * 0.35; p.ro = 1.35 - s * 0.35; p.side = s * 0.16; p.roll = c * 0.08; p.ll = 0.1; p.rl = -0.1; p.tilt = -s * 0.15;
    },
    surf: function (p, t, a) {
      p.sq = 0.94; p.spin = 0; p.twist = 0.7; p.turn = -0.6; p.ll = -0.45; p.rl = 0.45; p.llo = p.rlo = 0.2; p.lo = 1.2 + sin(t * 3) * 0.2; p.ro = 1.05 - sin(t * 3) * 0.2;
      p.side = (a.steer || 0) * 0.35; p.lean = 0.15;
    },
    ski: function (p, t, a) { p.sq = 0.9; p.lean = 0.45; p.nod = -0.35; p.la = p.ra = -0.75; p.lo = p.ro = 0.22; p.ll = p.rl = -0.32; p.side = (a.steer || 0) * 0.4; },
    swim: function (p, t, a) {
      var s = sin(t * 6), c = cos(t * 6);
      p.pitch = 1.35; p.la = -PI + 0.4 + s * 1.3; p.ra = -PI + 0.4 - s * 1.3; p.lo = p.ro = 0.4; p.ll = sin(t * 12) * 0.35; p.rl = -sin(t * 12) * 0.35; p.roll = c * 0.18; p.nod = -0.7;
    },
    dig: function (p, t) {        // a pick: up slow, down hard
      var u = (t * 2.6) % 1, k = u < 0.62 ? PK.ease.inOutSine(u / 0.62) : 1 - PK.ease.inQuad((u - 0.62) / 0.38);
      p.la = p.ra = -0.75 - k * 2.0; p.lo = p.ro = -0.18; p.lean = 0.42 - k * 0.55; p.ll = -0.3; p.rl = 0.35; p.nod = 0.25 - k * 0.3; p.sq = 0.97 + k * 0.03;
    },
    saw: function (p, t) { var s = sin(t * 11); p.la = p.ra = -1.3 + s * 0.35; p.lo = p.ro = -0.15; p.lean = 0.35 + s * 0.06; p.ll = -0.35; p.rl = 0.35; },
    fish: function (p, t, a) { p.y = -1.55; p.ll = p.rl = -1.45; p.la = p.ra = -1.45 + sin(t * 1.6) * 0.06 + (a.reel ? sin(t * 18) * 0.12 : 0); p.lo = p.ro = -0.14; p.nod = 0.35; p.lean = 0.05; },
    pull: function (p, t) { var s = sin(t * 9); p.lean = -0.4; p.la = p.ra = -1.35 + s * 0.2; p.lo = p.ro = -0.15; p.ll = -0.5; p.rl = 0.05; p.nod = 0.2; p.pitch = -0.12; },
    throw: function (p, t) {
      var u = Math.min(1, t / 0.34);
      p.ra = u < 0.45 ? -2.2 - u * 2.2 : -3.2 + (u - 0.45) * 4.6; p.ro = 0.15; p.la = -0.9 + u * 0.7; p.lo = 0.4; p.twist = u < 0.45 ? 0.5 : 0.5 - (u - 0.45) * 1.8; p.ll = -0.45; p.rl = 0.4;
    },
    drum: function (p, t, a) {    // a.hitL, a.hitR: 1 at the strike, easing to 0
      p.la = -1.05 - (1 - (a.hitL || 0)) * 0.75; p.ra = -1.05 - (1 - (a.hitR || 0)) * 0.75; p.lo = p.ro = 0.06; p.nod = 0.12 + ((a.hitL || 0) + (a.hitR || 0)) * 0.1;
      var b = (a.beat || 0) * PI; p.y = abs(sin(b)) * 0.12; p.ll = sin(a.phase) * 0.55 * (a.speed > 0.4 ? 1 : 0); p.rl = -p.ll;
    },
    stop: function (p, t) { p.la = -PI / 2; p.lo = 0.05; p.ra = -2.75; p.ro = 0.22; p.nod = -0.05; p.llo = p.rlo = 0.14; p.y = sin(t * 3) * 0.02; },
    wave_on: function (p, t) { var s = sin(t * 9); p.la = -1.2; p.lo = 1.1; p.ra = -2.0 + s * 0.7; p.ro = 0.5; p.twist = -0.3; p.llo = p.rlo = 0.12; },
    conduct: function (p, t, a) { var b = (a.beat || t * 2) * PI; p.la = -1.9 + sin(b) * 0.5; p.ra = -1.9 - sin(b) * 0.5; p.lo = 0.4 + cos(b) * 0.3; p.ro = 0.4 - cos(b) * 0.3; p.nod = sin(b * 2) * 0.1; p.y = abs(sin(b)) * 0.06; },
    guard: function (p) { p.la = p.ra = 0.5; p.lo = p.ro = 0.35; p.llo = p.rlo = 0.16; p.nod = -0.08; },
    sleep: function (p, t) { p.pitch = -PI / 2; p.y = -2.15; p.la = p.ra = -0.35; p.lo = p.ro = 0.1; p.sq = 1 + sin(t * 1.6) * 0.015; },
    doze: function (p, t) { p.y = -1.55; p.ll = p.rl = -1.5; p.la = p.ra = -0.3; p.nod = 0.65 + sin(t * 1.3) * 0.08; p.lean = 0.12; p.tilt = 0.14; },
    dizzy: function (p, t) { p.tilt = sin(t * 5) * 0.32; p.nod = cos(t * 5) * 0.22; p.roll = sin(t * 5 + 1) * 0.12; p.pitch = cos(t * 5 + 1) * 0.08; p.la = p.ra = -0.2; p.lo = p.ro = 0.35; p.sq = 0.97; },
    sad: function (p, t) { p.nod = 0.6; p.lean = 0.2; p.la = p.ra = -0.1; p.lo = p.ro = 0.02; p.y = sin(t * 1.5) * 0.02; p.sq = 0.97; },
    scared: function (p, t) { var j = sin(t * 38) * 0.03; p.la = p.ra = -2.3; p.lo = p.ro = -0.25; p.lean = 0.12; p.x = j; p.sq = 0.95; p.ll = 0.06; p.rl = -0.06; p.nod = 0.1; },
    // ---- one-shots (play), which also work as states
    cheer: function (p, t, a) { var s = abs(sin(t * 6 + a.seed)); p.la = p.ra = -2.75 - s * 0.25; p.lo = p.ro = 0.28 + s * 0.12; p.y = s * 0.55; p.nod = -0.18; p.ll = -s * 0.25; p.rl = s * 0.2; },
    clap: function (p, t) { var s = sin(t * 16) * 0.5 + 0.5; p.la = p.ra = -1.55; p.lo = p.ro = -0.28 + s * 0.42; p.nod = -0.05; },
    wave: function (p, t) { p.ra = -2.9; p.ro = 0.2 + sin(t * 12) * 0.32; p.la = 0; p.tilt = 0.08; },
    point: function (p) { p.ra = -1.55; p.ro = 0; p.la = 0.2; p.lo = 0.25; p.twist = 0.2; },
    fist: function (p, t) { var u = Math.min(1, t / 0.18); p.ra = -2.9 * PK.ease.outBack(u); p.ro = 0.05; p.la = 0.3; p.nod = -0.12; p.y = Math.max(0, sin(Math.min(1, t / 0.4) * PI)) * 0.45; },
    salute: function (p) { p.ra = -2.35; p.ro = -0.5; p.la = 0; p.lo = 0.02; p.nod = -0.05; },
    shrug: function (p, t) { var u = Math.min(1, t * 6); p.la = p.ra = -0.9 * u; p.lo = p.ro = 0.75 * u; p.tilt = 0.2 * u; },
    think: function (p, t) { p.ra = -2.15; p.ro = -0.4; p.la = -0.75; p.lo = -0.35; p.nod = 0.1; p.tilt = 0.16 + sin(t * 1.2) * 0.05; },
    bow: function (p, t) { var u = sin(PK.clamp01(t / 1.2) * PI); p.lean = 1.15 * u; p.nod = 0.4 * u; p.ra = -1.0 * u; p.ro = -0.5 * u; p.la = 0.5 * u; },
    hit: function (p, t) { var u = Math.max(0, 1 - t / 0.3); p.lean = -0.5 * u; p.la = p.ra = -1.1 * u; p.lo = p.ro = 0.07 + 0.7 * u; p.nod = -0.4 * u; },
    gulp: function (p, t) { p.la = p.ra = -2.45; p.lo = p.ro = -0.28; p.nod = -0.35 + sin(t * 14) * 0.08; },
    stomp: function (p, t) { var u = (t * 2) % 1; p.ll = u < 0.5 ? -1.2 : 0; p.sq = u >= 0.5 && u < 0.65 ? 0.9 : 1; p.la = p.ra = 0.4; p.lo = p.ro = 0.4; p.nod = 0.12; },

    // ---- dances: a.beat runs the clock, one whole number a beat
    d_bounce: function (p, t, a) { var b = a.beat, s = abs(sin(b * PI)); p.y = s * 0.32; p.sq = 0.93 + s * 0.09; p.la = p.ra = -1.3 - s * 0.6; p.lo = p.ro = 0.3; p.tilt = sin(b * PI) * 0.12; },
    d_sway: function (p, t, a) { var s = sin(a.beat * PI); p.side = s * 0.24; p.hipX = -s * 0.2; p.hipR = s * 0.12; p.la = p.ra = -2.8; p.lo = 0.15 + s * 0.3; p.ro = 0.15 - s * 0.3; p.tilt = -s * 0.2; },
    d_twist: function (p, t, a) { var s = sin(a.beat * PI); p.twist = s * 0.5; p.hipT = -s * 0.5; p.la = -1.4 + s * 0.4; p.ra = -1.4 - s * 0.4; p.lo = p.ro = 0.1; p.sq = 0.93 + abs(s) * 0.03; },
    d_disco: function (p, t, a) {
      var up = Math.floor(PK.mod(a.beat, 2)) === 0, e = PK.ease.outBack(PK.clamp01(PK.mod(a.beat, 1) * 4));
      p.ra = up ? -0.4 - 2.3 * e : -2.7 + 2.3 * e; p.ro = up ? 0.55 : 0.1; p.la = 0.35; p.lo = 0.4; p.hipR = up ? 0.12 : -0.12; p.twist = up ? -0.25 : 0.25; p.turn = up ? 0.35 : -0.1;
    },
    d_robot: function (p, t, a) {
      var k = Math.floor(PK.mod(a.beat, 4)), q = [[-1.57, 0, 0.3], [-1.57, -1.57, -0.3], [0, -1.57, 0.3], [-2.9, 0, 0]][k];
      p.la = q[0]; p.ra = q[1]; p.turn = q[2]; p.twist = q[2] * 0.6; p.lo = p.ro = 0.12; p.sq = PK.mod(a.beat, 1) < 0.15 ? 0.95 : 1;
    },
    d_chicken: function (p, t, a) { var f = abs(sin(a.beat * TAU)); p.la = p.ra = -0.2; p.lo = p.ro = 0.35 + f * 0.75; p.sq = 0.86 + f * 0.05; p.lean = 0.3; p.nod = -0.2 + sin(a.beat * TAU) * 0.22; p.llo = p.rlo = 0.16; },
    d_wave: function (p, t, a) { var s = a.beat * PI; p.la = p.ra = 0; p.lo = 1.5 + sin(s) * 0.55; p.ro = 1.5 + sin(s + 2.2) * 0.55; p.side = sin(s + 1.1) * 0.15; p.y = abs(sin(s)) * 0.08; },
    d_kick: function (p, t, a) { var b = PK.mod(a.beat, 2), l = b < 1, u = sin(PK.clamp01(PK.mod(b, 1) * 1.6) * PI); p[l ? 'll' : 'rl'] = -1.5 * u; p.la = p.ra = -1.2; p.lo = p.ro = 0.9; p.y = u * 0.25; p.lean = -0.12 * u; },
    d_jack: function (p, t, a) { var u = 0.5 - 0.5 * cos(a.beat * PI); p.la = p.ra = 0; p.lo = p.ro = 0.15 + u * 2.6; p.llo = p.rlo = u * 0.4; p.y = sin(PK.mod(a.beat, 1) * PI) * 0.4; },
    d_floss: function (p, t, a) { var s = sin(a.beat * PI) > 0 ? 1 : -1, e = PK.clamp01(PK.mod(a.beat, 1) * 5); s *= e * 2 - 1 > 0 ? 1 : e; p.hipX = s * 0.24; p.hipR = s * 0.14; p.la = p.ra = -0.35; p.lo = -s * 0.65; p.ro = s * 0.65; p.side = -s * 0.08; },
    d_spin: function (p, t, a) { p.spin = PK.ease.inOutCubic(PK.mod(a.beat / 2, 1)) * TAU; p.la = p.ra = -2.9; p.lo = p.ro = 0.1; p.sq = 0.97; },
    d_shimmy: function (p, t, a) { var s = sin(a.beat * TAU * 2); p.twist = s * 0.22; p.lean = 0.12; p.la = p.ra = -0.6; p.lo = p.ro = 0.85; p.y = abs(sin(a.beat * PI)) * 0.1; },
    /* hands on the shoulders in front, a kick out on the last beat of four */
    d_conga: function (p, t, a) {
      var b = PK.mod(a.beat, 4), s = sin(a.beat * PI), k = b >= 3 ? sin((b - 3) * PI) : 0, l = PK.mod(Math.floor(a.beat / 4), 2) === 0;
      p.la = p.ra = -1.5; p.lo = p.ro = 0.02; p.ll = s * 0.45 * (1 - k); p.rl = -s * 0.45 * (1 - k); p[l ? 'llo' : 'rlo'] = k * 0.95; p.side = (l ? 1 : -1) * k * -0.2;
      p.hipR = s * 0.1; p.y = abs(s) * 0.14; p.nod = -0.08;
    }
  };
  P.d_conga_lead = function (p, t, a) { P.d_conga(p, t, a); var s = sin(a.beat * PI); p.la = -2.5 + s * 0.4; p.ra = -2.5 - s * 0.4; p.lo = p.ro = 0.35; };
  PK.POSES = P;
  PK.DANCES = Object.keys(P).filter(function (k) { return k.indexOf('d_') === 0 && k.indexOf('conga') < 0; });

  // ================================================================= faces
  /* Expressions, drawn the way the catalogue's faces are; worn for a moment
     over the player's own. */
  var K = '#1a1a1a';
  var FACES = {
    happy: [{ k: 'arc', x: -0.17, y: -0.04, r: 0.075, a0: 0.54, a1: 0.96, w: 0.045 }, { k: 'arc', x: 0.17, y: -0.04, r: 0.075, a0: 0.54, a1: 0.96, w: 0.045 },
            { k: 'poly', c: '#7a1f1f', pts: [[-0.17, 0.12], [0.17, 0.12], [0.12, 0.24], [0.04, 0.29], [-0.04, 0.29], [-0.12, 0.24]] },
            { k: 'ellipse', c: '#ff7a8a', x: 0, y: 0.25, w: 0.15, h: 0.07 }],
    shock: [{ k: 'ellipse', c: '#ffffff', x: -0.17, y: -0.07, w: 0.19, h: 0.25 }, { k: 'ellipse', c: '#ffffff', x: 0.17, y: -0.07, w: 0.19, h: 0.25 },
            { k: 'ellipse', x: -0.17, y: -0.06, w: 0.07, h: 0.09 }, { k: 'ellipse', x: 0.17, y: -0.06, w: 0.07, h: 0.09 },
            { k: 'ellipse', c: '#5a1a1a', x: 0, y: 0.22, w: 0.15, h: 0.2 }],
    dizzy: [{ k: 'line', x1: -0.24, y1: -0.13, x2: -0.1, y2: 0.01, w: 0.045 }, { k: 'line', x1: -0.1, y1: -0.13, x2: -0.24, y2: 0.01, w: 0.045 },
            { k: 'line', x1: 0.24, y1: -0.13, x2: 0.1, y2: 0.01, w: 0.045 }, { k: 'line', x1: 0.1, y1: -0.13, x2: 0.24, y2: 0.01, w: 0.045 },
            { k: 'line', x1: -0.14, y1: 0.2, x2: -0.05, y2: 0.16, w: 0.04 }, { k: 'line', x1: -0.05, y1: 0.16, x2: 0.05, y2: 0.22, w: 0.04 }, { k: 'line', x1: 0.05, y1: 0.22, x2: 0.14, y2: 0.17, w: 0.04 }],
    sleep: [{ k: 'arc', x: -0.17, y: -0.06, r: 0.075, a0: 0.06, a1: 0.44, w: 0.042 }, { k: 'arc', x: 0.17, y: -0.06, r: 0.075, a0: 0.06, a1: 0.44, w: 0.042 },
            { k: 'ellipse', c: '#7a2a2a', x: 0.01, y: 0.2, w: 0.09, h: 0.08 }],
    star: [{ k: 'star', c: '#f2a900', x: -0.17, y: -0.06, r: 0.13 }, { k: 'star', c: '#f2a900', x: 0.17, y: -0.06, r: 0.13 },
           { k: 'poly', c: '#7a1f1f', pts: [[-0.18, 0.12], [0.18, 0.12], [0.12, 0.27], [0, 0.32], [-0.12, 0.27]] }, { k: 'rect', c: '#ffffff', x: 0, y: 0.145, w: 0.28, h: 0.04 }],
    love: [{ k: 'heart', c: '#ff3b6b', x: -0.17, y: -0.05, s: 0.22 }, { k: 'heart', c: '#ff3b6b', x: 0.17, y: -0.05, s: 0.22 }, { k: 'arc', x: 0, y: 0.08, r: 0.15, a0: 0.07, a1: 0.43, w: 0.045 }],
    grit: [{ k: 'ellipse', x: -0.17, y: -0.02, w: 0.09, h: 0.13 }, { k: 'ellipse', x: 0.17, y: -0.02, w: 0.09, h: 0.13 },
           { k: 'line', x1: -0.27, y1: -0.19, x2: -0.09, y2: -0.12, w: 0.045 }, { k: 'line', x1: 0.27, y1: -0.19, x2: 0.09, y2: -0.12, w: 0.045 },
           { k: 'rect', x: 0, y: 0.2, w: 0.28, h: 0.12 }, { k: 'rect', c: '#ffffff', x: 0, y: 0.2, w: 0.24, h: 0.08 }, { k: 'line', x1: 0, y1: 0.16, x2: 0, y2: 0.24, w: 0.012 }, { k: 'line', x1: -0.12, y1: 0.2, x2: 0.12, y2: 0.2, w: 0.012 }],
    sad: [{ k: 'ellipse', x: -0.17, y: -0.03, w: 0.09, h: 0.12 }, { k: 'ellipse', x: 0.17, y: -0.03, w: 0.09, h: 0.12 }, { k: 'line', x1: -0.27, y1: -0.12, x2: -0.1, y2: -0.2, w: 0.04 },
          { k: 'line', x1: 0.27, y1: -0.12, x2: 0.1, y2: -0.2, w: 0.04 }, { k: 'arc', x: 0, y: 0.32, r: 0.12, a0: 0.58, a1: 0.92, w: 0.045 }, { k: 'ellipse', c: '#6ac8ff', x: 0.24, y: 0.1, w: 0.06, h: 0.1 }],
    cool: [{ k: 'rect', x: 0, y: -0.09, w: 0.66, h: 0.04 }, { k: 'rect', x: -0.17, y: -0.03, w: 0.26, h: 0.15 }, { k: 'rect', x: 0.17, y: -0.03, w: 0.26, h: 0.15 },
           { k: 'line', c: '#8a97ba', x1: -0.24, y1: -0.05, x2: -0.18, y2: 0, w: 0.022 }, { k: 'line', c: '#8a97ba', x1: 0.1, y1: -0.05, x2: 0.16, y2: 0, w: 0.022 }, { k: 'arc', x: 0.03, y: 0.1, r: 0.13, a0: 0.05, a1: 0.38, w: 0.045 }],
    cheeky: [{ k: 'ellipse', x: -0.17, y: -0.05, w: 0.09, h: 0.14 }, { k: 'arc', x: 0.17, y: -0.03, r: 0.075, a0: 0.54, a1: 0.96, w: 0.045 }, { k: 'arc', x: 0, y: 0.08, r: 0.15, a0: 0.06, a1: 0.44, w: 0.045 },
             { k: 'ellipse', c: '#ff6a7a', x: 0.06, y: 0.27, w: 0.11, h: 0.13 }]
  };
  void K;
  PK.FACES = FACES;
  function faceSlot(name) { return FACES[name] ? Textures.drawFace('pk_' + name, FACES[name]) : null; }

  // ================================================================ baking
  var ZERO = { armL: 0, armR: 0, legL: 0, legR: 0, armLZ: 0, armRZ: 0, lean: 0, bob: 0 };
  var baked = {};       // a look seen before is not cut up again

  function bake(desc) {
    var key = null;
    if (desc && desc.user_id && desc.updated_at) key = desc.user_id + ':' + desc.updated_at;
    if (key && baked[key]) return baked[key];
    var body = Avatar.body(desc), head = body.head || Avatar.RIG.head;
    var neck = head.neck.y + 0.02;
    var J = {
      hips: [0, body.pelvisY, 0], torso: [0, body.waistLine, 0], head: [0, neck, 0],
      armL: [body.arm.x, body.arm.pivotY, 0], armR: [-body.arm.x, body.arm.pivotY, 0],
      legL: [body.leg.x, body.leg.pivotY, 0], legR: [-body.leg.x, body.leg.pivotY, 0]
    };
    var limbs = { hips: [], torso: [], head: [], armL: [], armR: [], legL: [], legR: [] };
    var parts = Avatar.build(desc, { pose: ZERO, position: [0, 0, 0], yaw: 0, time: 0 });
    var hat = desc.items && desc.items.hat && desc.items.hat.data && desc.items.hat.data.parts || [];
    var back = desc.items && desc.items.back && desc.items.back.data && desc.items.back.data.parts || [];
    var loose = 0;
    parts.forEach(function (p) {
      var limb, spin = 0, k = p.k;
      if (k === 'arm') limb = p.p[0] > 0 ? 'armL' : 'armR';
      else if (k === 'leg' || k === 'foot') limb = p.p[0] > 0 ? 'legL' : 'legR';
      else if (k === 'hips') limb = 'hips';
      else if (k === 'head' || k === 'hair' || k === 'neck') limb = 'head';
      else if (k) limb = 'torso';
      else {
        if (loose < hat.length) { limb = 'head'; spin = hat[loose].spin || 0; }
        else { limb = 'torso'; spin = (back[loose - hat.length] || {}).spin || 0; }
        loose++;
      }
      var j = J[limb], dec = p.decSlot || (p.dec ? Textures.decal(p.dec) : null);
      limbs[limb].push({
        kind: p.t || 'box', m: X.make(p.p[0] - j[0], p.p[1] - j[1], p.p[2] - j[2], p.r ? p.r[0] : 0, p.r ? p.r[1] : 0, p.r ? p.r[2] : 0, p.s[0], p.s[1], p.s[2]),
        c: rgb(p.c), a: p.a === undefined ? 1 : p.a, st: p.st ? 1 : 0, mat: PK.Gfx.MATERIAL[p.m] || 0, dec: dec, dw: p.dw, spin: spin,
        big: Math.max(p.s[0], p.s[1], p.s[2]), face: k === 'head' ? 1 : 0
      });
    });
    var out = { limbs: limbs, J: J, body: body, armLen: body.arm.size[1], fem: body.gait === 'fem',
                hat: desc.items && desc.items.hat || null, shoulder: body.arm.pivotY };
    if (key) baked[key] = out;
    return out;
  }
  PK.bakeAvatar = bake;

  // ================================================================ puppets
  var NAMES = ['hips', 'torso', 'head', 'armL', 'armR', 'legL', 'legR'];
  var HOLDTURN = X.make(0, 0, 0, PI / 2, 0, 0);

  function Puppet(desc, o) {
    o = o || {};
    this.desc = desc || PK.standIn();
    this.b = bake(this.desc);
    this.name = this.desc.username || '';
    this.scale = o.scale || 1;
    this.pos = o.pos ? o.pos.slice() : [0, 0, 0];
    this.yaw = o.yaw || 0; this.pitch = 0; this.roll = 0;
    this.speed = 0; this.phase = 0; this.beat = 0; this.seed = o.seed === undefined ? Math.random() * 10 : o.seed;
    this.fem = this.b.fem;
    this.state = 'idle'; this.t = 0; this.fade = 1; this.fadeTime = 0.13;
    this.out = rest({}); this.from = rest({}); this.goal = rest({}); this.over = null; this.overPose = rest({});
    this.alpha = 1; this.flash = 0; this.glow = 0; this.ghost = null; this.visible = true;
    this.pivot = 2.75;                  // what pitch and roll turn about
    this.sq = new PK.Spring(1, 4.6, 0.32);
    this.mood = null; this.moodT = 0;
    this.held = {};
    this.M = {}; this.root = X.identity(); this.time = 0;
  }
  Puppet.prototype.to = function (state, fade) {
    if (state === this.state) return this;
    if (!P[state]) { console.warn('no pose called ' + state); return this; }
    for (var i = 0; i < KEYS.length; i++) this.from[KEYS[i]] = this.out[KEYS[i]];
    // a finished somersault must not unwind on the way out of it
    this.from.pitch = PK.wrapAngle(this.from.pitch); this.from.spin = PK.wrapAngle(this.from.spin); this.from.roll = PK.wrapAngle(this.from.roll);
    this.state = state; this.t = 0; this.fade = fade === 0 ? 1 : 0; this.fadeTime = fade === undefined ? 0.13 : Math.max(0.001, fade);
    return this;
  };
  /* over the top of whatever it is doing; ``whole`` for the legs as well */
  Puppet.prototype.play = function (name, sec, whole) {
    if (P[name]) this.over = { name: name, t: 0, d: sec || 1, whole: !!whole };
    return this;
  };
  Puppet.prototype.squash = function (k) { this.sq.kick(k * 26); return this; };
  Puppet.prototype.face = function (name, sec) { this.mood = name ? faceSlot(name) : null; this.moodT = sec === undefined ? 1e9 : sec; return this; };
  Puppet.prototype.hold = function (parts, o) {
    o = o || {};
    var hand = o.hand || 'R';
    if (!parts) { delete this.held[hand]; return this; }
    var turn = X.make(o.at ? o.at[0] : 0, o.at ? o.at[1] : 0, o.at ? o.at[2] : 0, o.rot ? o.rot[0] : 0, o.rot ? o.rot[1] : 0, o.rot ? o.rot[2] : 0, o.scale || 1);
    this.held[hand] = { list: parts.map(function (p) {
      return { kind: p.t || 'box', m: X.mul(turn, X.make(p.p[0], p.p[1], p.p[2], p.r ? p.r[0] : 0, p.r ? p.r[1] : 0, p.r ? p.r[2] : 0, p.s[0], p.s[1], p.s[2])),
               c: rgb(p.c), a: p.a === undefined ? 1 : p.a, st: p.st ? 1 : 0, mat: PK.Gfx.MATERIAL[p.m] || 0,
               dec: p.decSlot || (p.dec ? Textures.decal(p.dec) : null), dw: p.dw, spin: 0, big: 1 };
    }) };
    return this;
  };
  /* the item in the player's own hotbar, the way the game holds it */
  Puppet.prototype.holdItem = function (entry, hand) { if (entry && entry.data && entry.data.parts) this.hold(entry.data.parts, { hand: hand }); return this; };

  Puppet.prototype.update = function (dt) {
    this.time += dt; this.t += dt;
    var rate = this.speed > 0.05 ? PK.clamp(4.6 + this.speed * 0.30, 5, 19) : 0;
    this.phase += rate * dt;
    this.sq.update(dt);
    if (this.moodT > 0 && (this.moodT -= dt) <= 0) this.mood = null;
    this.flash = Math.max(0, this.flash - dt * 4);
    var g = rest(this.goal), o = this.out, i, k;
    (P[this.state] || P.idle)(g, this.t, this);
    if (this.fade < 1) {
      this.fade = Math.min(1, this.fade + dt / this.fadeTime);
      var u = PK.smooth(this.fade);
      for (i = 0; i < KEYS.length; i++) { k = KEYS[i]; o[k] = this.from[k] + (g[k] - this.from[k]) * u; }
    } else for (i = 0; i < KEYS.length; i++) o[KEYS[i]] = g[KEYS[i]];
    var v = this.over;
    if (v) {
      v.t += dt;
      var w = Math.min(1, v.t / 0.1, Math.max(0, (v.d - v.t) / 0.16));
      if (v.t >= v.d) this.over = null;
      else {
        var q = rest(this.overPose);
        P[v.name](q, v.t, this);
        for (i = 0; i < KEYS.length; i++) { k = KEYS[i]; if (v.whole || UPPER[k]) o[k] += (q[k] - o[k]) * w; }
      }
    }
    return this;
  };

  /* the eight matrices */
  Puppet.prototype.solve = function () {
    var p = this.out, J = this.b.J, s = this.scale, sq = PK.clamp(p.sq * this.sq.v, 0.35, 1.8), bulge = 1 / Math.sqrt(sq);
    var h = this.pivot;
    var root = X.make(this.pos[0], this.pos[1], this.pos[2], 0, this.yaw + p.spin, 0, s);
    var tip = X.make(p.x, p.y + h * sq, p.z, this.pitch + p.pitch, 0, this.roll + p.roll, 1);   // the feet stay put when it squashes
    root = X.mul(root, tip);
    root = X.mul(root, X.make(0, -h * sq, 0, 0, 0, 0, bulge, sq, bulge));
    this.root = root;
    var Mx = this.M;
    Mx.hips = X.mul(root, X.make(J.hips[0] + p.hipX, J.hips[1], J.hips[2], 0, p.hipT, p.hipR));
    Mx.torso = X.mul(root, X.make(J.torso[0] + p.hipX * 0.6, J.torso[1], J.torso[2], p.lean, p.twist, p.side));
    var T = J.torso;
    Mx.head = X.mul(Mx.torso, X.make(J.head[0] - T[0], J.head[1] - T[1], J.head[2] - T[2], p.nod, p.turn, p.tilt));
    // out to the side first, then swing: Rx * Rz, with the arm's own twist inside
    Mx.armL = X.mul(Mx.torso, limb(J.armL, T, p.la, p.lo, p.lt));
    Mx.armR = X.mul(Mx.torso, limb(J.armR, T, p.ra, -p.ro, p.rt));
    Mx.legL = X.mul(Mx.hips, limb(J.legL, J.hips, p.ll, p.llo, 0));
    Mx.legR = X.mul(Mx.hips, limb(J.legR, J.hips, p.rl, -p.rlo, 0));
    return this;
  };
  function limb(j, from, swing, out, twist) {
    var m = X.make(j[0] - from[0], j[1] - from[1], j[2] - from[2], swing, 0, out);
    return twist ? X.mul(m, X.make(0, 0, 0, 0, twist, 0)) : m;
  }

  var tmp = new Array(12);
  Puppet.prototype.draw = function (g, o) {
    if (!this.visible || this.alpha <= 0.003) return;
    this.solve();
    var far = o && o.far, a = this.alpha, ghost = this.ghost ? rgb(this.ghost) : null, i, n, q, m, list;
    for (n = 0; n < NAMES.length; n++) {
      m = this.M[NAMES[n]]; list = this.b.limbs[NAMES[n]];
      for (i = 0; i < list.length; i++) {
        q = list[i];
        if (far && q.big < 0.3) continue;
        var at = q.spin ? X.mul(m, X.mul(X.make(0, 0, 0, 0, this.time * q.spin, 0), q.m)) : X.mul(m, q.m, tmp);
        var dec = q.face && this.mood ? this.mood : q.dec;
        if (ghost) g.pushXf(q.kind, at, ghost, 0.30 * a, 0, 2, 0.4);
        else g.pushXf(q.kind, at, q.c, q.a * a, q.st, q.mat, this.glow, dec, q.dw, this.flash);
      }
    }
    for (var hand in this.held) {
      m = X.mul(X.mul(this.M['arm' + hand], X.make(0, -this.b.armLen, 0)), HOLDTURN);
      list = this.held[hand].list;
      for (i = 0; i < list.length; i++) {
        q = list[i];
        g.pushXf(q.kind, X.mul(m, q.m, tmp), ghost || q.c, ghost ? 0.3 * a : q.a * a, q.st, ghost ? 2 : q.mat, 0, q.dec, q.dw, this.flash);
      }
    }
    // an Unusual hat's effect follows it here too
    var hat = this.b.hat;
    if (!ghost && a > 0.9 && g.fx && hat && hat.effect_def && !(o && o.plain)) g.fx.emitter('hat' + this.seed, hat.effect_def, this.head(0.6));
  };
  Puppet.prototype.head = function (up) { return X.point(this.M.head || this.solve().M.head, 0, 1.4 + (up || 0), 0); };
  Puppet.prototype.chest = function () { return X.point(this.M.torso || this.solve().M.torso, 0, 1.2, 0); };
  Puppet.prototype.hand = function (side) { return X.point(this.M['arm' + (side || 'R')] || this.solve().M['arm' + (side || 'R')], 0, -this.b.armLen, 0); };
  Puppet.prototype.foot = function (side) { return X.point(this.M['leg' + (side || 'R')] || this.solve().M['leg' + (side || 'R')], 0, -2, 0); };
  Puppet.prototype.free = function (g) { if (g && g.fx) g.fx.ps.clearEmitter('hat' + this.seed); };
  PK.Puppet = Puppet;

  /* somebody to be when there is nobody: the classic look */
  PK.standIn = function (i) {
    var skins = ['#f5cd30'], tops = ['#0d69ac', '#c4281c', '#2f9e55', '#8b3fd6', '#e8963a', '#1fa8a0'], legs = ['#a4bd47', '#1b2a35', '#5a4632', '#2c4a7c'];
    i = i || 0;
    return { user_id: 0, username: 'Nooger', body_type: i % 2 ? 'female' : 'male',
             colors: { head: skins[0], torso: tops[i % tops.length], hips: legs[i % legs.length], left_arm: skins[0], right_arm: skins[0], left_leg: legs[i % legs.length], right_leg: legs[i % legs.length] },
             items: { face: { item_id: 'pk_face_plain', data: { shapes: [{ k: 'ellipse', x: -0.16, y: -0.08, w: 0.1, h: 0.17, c: '#1a1a1a' }, { k: 'ellipse', x: 0.16, y: -0.08, w: 0.1, h: 0.17, c: '#1a1a1a' },
                                                                         { k: 'arc', x: 0, y: 0.05, r: 0.2, a0: 0.07, a1: 0.43, w: 0.045, c: '#1a1a1a' }] } } } };
  };
  /* the platform's mannequin (static/js/game/mannequin.js): anybody a map has
     standing about in it, faceless and in its own colours */
  PK.mannequin = function (o) {
    o = o || {};
    var skin = o.skin || '#e8d9b8', top = o.top || '#6a5a48', legs = o.legs || '#3a3d42', items = {};
    if (o.hat) items.hat = { item_id: 'pk_hat', data: { parts: o.hat } };
    return new Puppet({ user_id: 0, username: '', body_type: o.body || 'male', items: items,
                        colors: { head: skin, left_arm: skin, right_arm: skin, torso: top, hips: legs, left_leg: legs, right_leg: legs } }, o);
  };

  // =================================================================== pets
  /* The player's own companion, if one follows them about.
       pet.pos, pet.yaw, pet.speed, pet.act('cheer'); pet.follow(target, yaw, dt) */
  function PetActor(desc) {
    this.desc = desc; this.pos = [0, 0, 0]; this.yaw = 0; this.speed = 0; this.t = 0; this.pose = global.Pet ? Pet.restPose() : null;
    this.species = global.Pet ? Pet.species(desc) : null; this.act_ = null; this.actT = 0; this.air = 0; this.vy = 0; this.scale = 1; this.visible = true;
  }
  PetActor.prototype.act = function (name) { this.act_ = name; this.actT = 0; return this; };
  PetActor.prototype.hop = function (v) { if (this.air <= 0.01) this.vy = v || 9; };
  PetActor.prototype.follow = function (at, yaw, dt, o) {
    o = o || {};
    var side = o.side === undefined ? 2.2 : o.side, back = o.back === undefined ? 2.6 : o.back;
    var gx = at[0] + cos(yaw) * side - sin(yaw) * back, gz = at[2] - sin(yaw) * side - cos(yaw) * back;
    var x = this.pos[0], z = this.pos[2], k = 1 - Math.exp(-(o.rate || 7) * dt);
    this.pos[0] += (gx - x) * k; this.pos[2] += (gz - z) * k; this.pos[1] = at[1];
    var d = Math.hypot(this.pos[0] - x, this.pos[2] - z);
    this.speed = PK.approach(this.speed, d / Math.max(dt, 1e-3), 10, dt);
    this.yaw = PK.approachAngle(this.yaw, this.speed > 1 ? Math.atan2(this.pos[0] - x, this.pos[2] - z) : yaw, 9, dt);
  };
  PetActor.prototype.update = function (dt) {
    if (!global.Pet) return;
    this.t += dt; this.actT += dt;
    this.vy -= 34 * dt; this.air = Math.max(0, this.air + this.vy * dt); if (this.air === 0) this.vy = Math.max(0, this.vy);
    var goal = Pet.restPose(), dur = this.act_ && Pet.DURATION[this.act_];
    if (this.act_ && dur && this.actT > dur) this.act_ = null;
    var gait = Pet.gait(this.species, this.speed, true);
    var name = this.act_ || (this.air > 0.3 ? 'cheer' : gait);
    Pet.act(name, this.act_ ? this.actT : this.t * (gait === 'run' ? 1.15 : 1), this.speed, goal);
    this.pose = Pet.blend(this.pose, goal, Math.min(1, dt * 12));
    this.pose.spin = goal.spin;
  };
  PetActor.prototype.draw = function (g) {
    if (!global.Pet || !this.visible) return;
    var parts = Pet.build(this.desc, { position: [this.pos[0], this.pos[1] + this.air, this.pos[2]], yaw: this.yaw, pose: this.pose, time: this.t });
    for (var i = 0; i < parts.length; i++) g.push(parts[i]);
  };
  PetActor.prototype.head = function () { return Pet.headTop([this.pos[0], this.pos[1] + this.air, this.pos[2]], this.pose); };
  PK.PetActor = PetActor;

  // ================================================================ animals
  /* The worlds' own creatures (static/js/game/fauna.js), one at a time:
       var cow = PK.animal('cow', 3);
       cow.go([x, y, z], dt, {graze: 1});   // where it is now; it finds its feet
       cow.draw(g);
     Birds the same, with bird.fly(on) for the air.  ``size`` scales one. */
  PK.animal = function (kind, seed, o) {
    var F = global.Fauna, R = global.Rigs;
    if (!F || !R) return null;
    o = o || {};
    var bird = !!F.BIRD[kind], A = bird ? F.bird(kind, seed || 1) : F.quad(kind, seed || 1);
    if (o.size) A.k *= o.size;
    var a = { kind: kind, bird: bird, A: A, size: A.k, t: (seed || 1) * 3.1, pos: [0, 0, 0], yaw: 0, visible: true };
    if (bird) {
      a.S = { pos: [0, 0, 0], yaw: 0, pitch: 0, roll: 0, spread: 0, legs: 1, flap: 0, glide: 0, peck: 0, look: 0 };
      a.air = 0;
      a.fly = function (on) { a.air = on ? 1 : 0; return a; };
      a.go = function (p, dt, want) {
        var dx = p[0] - a.pos[0], dz = p[2] - a.pos[2], sp = Math.hypot(dx, dz) / Math.max(dt, 1e-3);
        a.t += dt;
        if (sp > 0.3) a.yaw = PK.approachAngle(a.yaw, Math.atan2(dx, dz), 9, dt);
        a.pos = p.slice(); a.S.pos = p; a.S.yaw = a.yaw;
        a.S.spread = PK.approach(a.S.spread, a.air, 9, dt); a.S.legs = 1 - a.S.spread;
        a.S.flap += dt * (want && want.rate || 11) * (a.air ? 1 : 0); a.S.glide = want && want.glide || 0;
        a.S.peck = want && want.peck ? 0.5 + 0.5 * sin(a.t * 7) : 0; a.S.look = want && want.look !== undefined ? want.look : sin(a.t * 0.9) * 0.5;
        a.S.roll = want && want.roll || 0; a.S.pitch = want && want.pitch || 0;
        // a waddle, for the ones on foot
        if (!a.air && sp > 0.4) a.S.roll = sin(a.t * 14) * 0.13;
      };
    } else {
      a.S = F.state([0, 0, 0], 0, A.seed);
      a.go = function (p, dt, want) { a.t += dt; a.pos = p.slice(); F.drive(A, a.S, p, Math.max(dt, 1e-3), a.t, want || {}); a.yaw = a.S.yaw; };
      a.face = function (yaw) { a.S.yaw = yaw; a.yaw = yaw; };
    }
    a.draw = function (g, lod) {
      if (!a.visible) return;
      if (!g.pen) g.pen = new R.Pen(g);
      g.pen.eye = g.eye; g.pen.blocks = true;
      F.draw(g.pen, A, a.S, a.t, lod === undefined ? 1 : lod);
      g.pen.blocks = false;
    };
    return a;
  };
})(typeof window !== 'undefined' ? window : globalThis);
