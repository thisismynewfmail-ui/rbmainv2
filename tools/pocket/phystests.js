#!/usr/bin/env node
/* PK.Phys2D put through its paces, headless (no browser, no server):

     node tools/pocket/phystests.js             everything, a minute or so
     node tools/pocket/phystests.js bullets     only the groups with that word
                                                in their name

   Each group builds small worlds and compares what happens with what ought to:
   with a sum on paper where there is one (a pendulum's swing, the angle a
   block starts to slide at), and otherwise with common sense (a tower stands,
   a heap comes to rest, nothing goes through a wall).  The builders at the top
   -- tower, pyramid, cards, frame, castle -- double as examples of how to put a
   structure together for the engine.

   The exit code is the number of failures. */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var child = require('child_process');

var FILE = path.join(__dirname, '..', '..', 'static', 'js', 'pocket', 'phys2d.js');
var SOURCE = fs.readFileSync(FILE, 'utf8');
vm.runInThisContext(SOURCE, { filename: 'phys2d.js' });
var PK = globalThis.PK;

var STEP = 1 / 60, G = 30;
var passed = 0, failed = 0, only = process.argv[2] || '';
function check(name, ok, detail) {
  if (ok) passed++; else failed++;
  console.log((ok ? '  PASS  ' : '  FAIL  ') + name + (detail === undefined ? '' : '   ' + detail));
}
function group(name, fn) {
  if (only.indexOf('--') === 0 || name.indexOf(only) < 0) return;
  console.log('\n' + name);
  fn();
}
function near(a, b, rel) { return Math.abs(a - b) <= Math.abs(b) * rel; }
function pct(a, b) { return ((a / b - 1) * 100).toFixed(2) + '%'; }

/* a seeded stream of its own, so that the tests are the same every time */
function rng(s) {
  function r() {
    s = (s + 0x6D2B79F5) >>> 0;
    var t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  r.at = function (v) { if (v !== undefined) s = v; return s; };
  return r;
}

// ================================================================== builders
function world(o) { return new PK.Phys2D(o || {}); }
function box(w, x, y, wide, high, o) {
  var d = { shape: 'box', w: wide, h: high, x: x, y: y };
  for (var k in o || {}) d[k] = o[k];
  return w.add(d);
}
function ground(w) { return box(w, 0, -1, 160, 2, { type: 'static' }); }
function walls(w, x) { box(w, -x - 0.5, 100, 1, 200, { type: 'static' }); box(w, x + 0.5, 100, 1, 200, { type: 'static' }); }

function tower(w, n, wide, high) {
  var l = [];
  for (var i = 0; i < n; i++) l.push(box(w, 0, high * (i + 0.5), wide, high));
  return l;
}
function pyramid(w, n) {
  var l = [];
  for (var r = 0; r < n; r++) for (var c = 0; c < n - r; c++) l.push(box(w, (c - (n - r - 1) / 2) * 1.02, r + 0.5, 1, 1));
  return l;
}
/* A-frames of leaning cards, flat ones across their points, and the next
   storey on those.  The outer flat ones reach right over the outer points, or
   one card of the pair would carry everything and slip, here as at home. */
function cards(w, storeys, lean, mu) {
  var l = [], L = 2, t = 0.1, a = lean || 0.33, s = Math.sin(a), c = Math.cos(a);
  var cx = L / 2 * s + t / 2 * c, cy = L / 2 * c + t / 2 * s, H = L * c + t * s, span = 2 * (L * s + t * c) + 0.02, o = { friction: mu || 0.6 };
  for (var r = 0; r < storeys; r++) {
    var n = storeys - r, y = r * (H + t), i, x;
    for (i = 0; i < n; i++) {
      x = (i - (n - 1) / 2) * span;
      l.push(box(w, x - cx, y + cy, t, L, { a: -a, friction: o.friction }), box(w, x + cx, y + cy, t, L, { a: a, friction: o.friction }));
    }
    for (i = 0; i < n - 1; i++) {
      var from = (i - (n - 1) / 2) * span + (i ? 0.005 : -0.2), to = (i + 1 - (n - 1) / 2) * span + (i < n - 2 ? -0.005 : 0.2);
      l.push(box(w, (from + to) / 2, y + H + t / 2, to - from, t, o));
    }
  }
  return l;
}
/* pillars and planks, storey on storey */
function frame(w, bays, storeys) {
  var l = [];
  for (var s = 0; s < storeys; s++) {
    var y = s * 2.4, b;
    for (b = 0; b <= bays; b++) l.push(box(w, (b - bays / 2) * 3, y + 1, 0.5, 2));
    for (b = 0; b < bays; b++) l.push(box(w, (b - (bays - 1) / 2) * 3, y + 2.2, 3, 0.4));
  }
  return l;
}
/* two brick towers with battlements and roofs, a hall of three storeys between
   them with things standing about in it, bricks and a roof on that: 104 pieces */
function castle(w) {
  var l = [], i, r, s, y;
  [-9, 9].forEach(function (x) {
    for (r = 0; r < 9; r++) {
      if (r % 2) l.push(box(w, x, r + 0.5, 3, 1));
      else for (i = -1; i <= 1; i++) l.push(box(w, x + i, r + 0.5, 1, 1));
    }
    for (i = -1; i <= 1; i++) l.push(box(w, x + i * 1.25, 9.4, 0.5, 0.8));
    l.push(w.add({ shape: 'poly', pts: [[-1.6, 0], [1.6, 0], [0, 1.8]], x: x, y: 9.8 }));
  });
  for (s = 0; s < 3; s++) {
    y = s * 2.4;
    for (i = 0; i <= 4; i++) l.push(box(w, -6 + i * 3, y + 1, 0.6, 2));
    for (i = 0; i < 4; i++) l.push(box(w, -4.5 + i * 3, y + 2.2, 3, 0.4));
    for (i = 0; i < 4; i++) l.push(i % 2 ? w.add({ shape: 'circle', r: 0.45, x: -4.5 + i * 3, y: y + 0.45 }) : box(w, -4.5 + i * 3, y + 0.4, 0.8, 0.8));
  }
  for (r = 0; r < 4; r++) for (i = 0; i < 6 - r; i++) l.push(box(w, (i - (5 - r) / 2) * 1.5, 7.6 + r * 0.8, 1.5, 0.8));
  l.push(w.add({ shape: 'poly', pts: [[-2.4, 0], [2.4, 0], [0, 2]], x: 0, y: 10.4 }));
  return l;
}
var BALL = { shape: 'circle', r: 0.8, x: -30, y: 6, vx: 55, vy: 8, density: 4, bullet: true };

// ================================================================ measuring
function run(w, seconds, each) { for (var i = 0, n = Math.round(seconds * 60); i < n; i++) { if (each) each(i); w.step(STEP); } }
function poses(l) { return l.map(function (b) { return [b.x, b.y, b.a]; }); }
function drift(l, from) {
  var d = 0;
  l.forEach(function (b, i) { d = Math.max(d, Math.abs(b.x - from[i][0]), Math.abs(b.y - from[i][1]), Math.abs(b.a - from[i][2])); });
  return d;
}
function energy(w) {
  var e = 0;
  w.bodies.forEach(function (b) {
    if (b.type === 'dynamic') e += 0.5 * b.mass * (b.vx * b.vx + b.vy * b.vy) + 0.5 * b.inertia * b.w * b.w - b.mass * (w.gravity[0] * b.cx + w.gravity[1] * b.cy);
  });
  return e;
}
function finite(w) { return w.bodies.every(function (b) { return [b.x, b.y, b.a, b.vx, b.vy, b.w].every(isFinite); }); }

// ================================================================== standing
/* As it is built, for 20 seconds: once left to fall asleep, once kept awake
   the whole time (which is what a tower next to a rolling ball has to bear) */
function stands(name, build, limit) {
  var w = world(), l, from, at = -1, w2, l2, from2;
  ground(w); l = build(w); from = poses(l);
  run(w, 20, function (i) { if (at < 0 && w.stats.bodies && w.stats.awake === 0) at = i / 60; });
  var d1 = drift(l, from);
  w2 = world({ sleeping: false }); ground(w2); l2 = build(w2); from2 = poses(l2);
  run(w2, 20);
  var d2 = drift(l2, from2);
  check(name + ' (' + l.length + ' pieces)', d1 < limit && d2 < limit && w.stats.awake === 0,
        'drift ' + d1.toFixed(4) + ', kept awake ' + d2.toFixed(4) + ', asleep after ' + at.toFixed(1) + ' s, last speed ' + w2.stats.fastest.toExponential(1));
}

group('standing', function () {
  stands('a tower 12 high', function (w) { return tower(w, 12, 2, 1); }, 0.02);
  stands('a thin tower 12 high', function (w) { return tower(w, 12, 0.5, 1); }, 0.02);
  stands('a tower 20 high', function (w) { return tower(w, 20, 1, 1); }, 0.02);
  stands('a pyramid', function (w) { return pyramid(w, 9); }, 0.02);
  stands('a big pyramid', function (w) { return pyramid(w, 15); }, 0.02);
  stands('a house of cards, 3 storeys', function (w) { return cards(w, 3); }, 0.02);
  stands('a house of cards, 6 storeys', function (w) { return cards(w, 6); }, 0.02);
  stands('pillars and planks, 6 storeys', function (w) { return frame(w, 4, 6); }, 0.02);
  stands('the castle', castle, 0.02);

  // a great weight on two small blocks, let go at once: hard for a solver that
  // goes from contact to contact, for the small ones can only pass on a little
  // of it at a time.  It must not sink, and it must not start to hop.
  var w, b;
  [100, 400, 1000].forEach(function (times) {
    w = world({ sleeping: false }); ground(w); box(w, -2, 0.25, 0.5, 0.5); box(w, 2, 0.25, 0.5, 0.5); b = box(w, 0, 3, 5, 5, { density: times / 100 });
    run(w, 10);
    check(times + ' times its weight on two small blocks', Math.abs(b.y - 3) < 0.02 && w.stats.fastest < (times > 400 ? 0.1 : 0.01), 'sank ' + (3 - b.y).toFixed(4) + ', last speed ' + w.stats.fastest.toExponential(1));
  });

  // asleep is asleep
  w = world(); ground(w); var l = castle(w);
  run(w, 5);
  var h = JSON.stringify(poses(l));
  run(w, 20);
  check('asleep, it does not move at all', h === JSON.stringify(poses(l)));
});

/* The solver goes from contact to contact, in an order that comes from the one
   things were added in.  Nobody building a level thinks of that, so it must not
   matter: the same structures, put together in any order at all. */
group('standing, whatever order it is built in', function () {
  [['a tower 12 high', function (w) { return tower(w, 12, 1, 1); }], ['a house of cards, 5 storeys', function (w) { return cards(w, 5); }],
   ['pillars and planks', function (w) { return frame(w, 4, 5); }], ['the castle', castle]].forEach(function (c) {
    var plan = [], worst = 0, fast = 0;
    c[1]({ add: function (o) { plan.push(o); return o; } });
    for (var seed = 1; seed <= 8; seed++) {
      var R = rng(seed), w = world({ sleeping: false }), l = plan.slice(), i, j, t, from;
      for (i = l.length - 1; i > 0; i--) { j = Math.floor(R() * (i + 1)); t = l[i]; l[i] = l[j]; l[j] = t; }
      if (seed % 2) ground(w);
      l = l.map(function (o) { return w.add(o); });
      if (seed % 2 === 0) ground(w);
      from = poses(l);
      run(w, 8);
      worst = Math.max(worst, drift(l, from)); fast = Math.max(fast, w.stats.fastest);
    }
    check(c[0] + ', 8 ways', worst < 0.02 && fast < 0.01, 'worst drift ' + worst.toFixed(4) + ', last speed ' + fast.toExponential(1));
  });
  [1 / 120, 1 / 50, 1 / 30].forEach(function (dt) {
    var w = world({ sleeping: false }), l, from;
    ground(w); l = castle(w); from = poses(l);
    for (var i = 0; i < 8 / dt; i++) w.step(dt);
    check('the castle in steps of 1/' + Math.round(1 / dt), drift(l, from) < 0.02 && w.stats.fastest < 0.01, 'drift ' + drift(l, from).toFixed(4));
  });
});

group('settled before it starts', function () {
  [['the castle', castle], ['cards, 7 storeys', function (w) { return cards(w, 7); }], ['a tower 30 high', function (w) { return tower(w, 30, 1, 1); }]].forEach(function (c) {
    var w = world(), l, from, loose;
    ground(w); l = c[1](w); from = poses(l);
    loose = w.settle();
    w.step(STEP); w.step(STEP);
    var asleep = w.stats.awake === 0;
    run(w, 5);
    check(c[0] + ' starts out asleep', loose.length === 0 && asleep && drift(l, from) < 0.001, 'drift ' + drift(l, from).toExponential(1));
  });
  // what cannot stand is pointed out
  var w = world(), a, b;
  ground(w); a = box(w, 0, 0.5, 2, 1); b = box(w, 1.2, 1.5, 2, 1); box(w, 8, 0.5, 1, 1);
  var loose = w.settle();
  check('it names what nothing holds up', loose.indexOf(b) >= 0 && loose.length <= 2, loose.length + ' of ' + (w.bodies.length - 1));
  void a;
});

group('balance', function () {
  // a brick pushed out over the edge of the one below: half way is the limit
  [[0.95, true], [1.05, false]].forEach(function (c) {
    var w = world(), b;
    ground(w); box(w, 0, 0.5, 2, 1); b = box(w, c[0], 1.5, 2, 1);
    run(w, 6);
    check('a brick ' + c[0] + ' of 1 over the edge ' + (c[1] ? 'stays' : 'falls'), (b.y > 1.49) === c[1], 'y ' + b.y.toFixed(3));
  });
  // four bricks, each out by half, a quarter, a sixth of its length...
  [[0.97, true], [1.03, false]].forEach(function (c) {
    var w = world(), l = [], x = 0;
    ground(w);
    for (var i = 0; i < 5; i++) { l.push(box(w, x, i + 0.5, 4, 1)); x += c[0] * 2 / (4 - i || 1); }
    run(w, 8);
    check('the bricklayers\' overhang at ' + c[0] + ' ' + (c[1] ? 'stands' : 'falls'), (l[4].y > 4.49) === c[1], 'reaching out ' + l[3].x.toFixed(2) + ' of 4');
  });
  // a tall block tipped to one side of its balance and the other
  [-0.03, 0.03].forEach(function (d) {
    var w = world(), a = Math.atan(1 / 4) + d, b;
    ground(w);
    b = box(w, 0, Math.cos(a) * 2 + Math.sin(a) * 0.5, 1, 4, { a: -a, friction: 1 });
    run(w, 5);
    var down = Math.abs(b.a) > 1;
    check('a tall block let go ' + (d < 0 ? 'short of' : 'past') + ' its balance goes ' + (d < 0 ? 'back' : 'over'), down === d > 0, 'angle ' + b.a.toFixed(3));
  });
});

// =================================================================== the sums
group('sums: falling, sliding, rolling, bouncing', function () {
  var w = world(), b, i;
  b = box(w, 0, 0, 1, 1, { vx: 7 });
  run(w, 2);
  check('free fall', near(b.y, -G * 4 / 2, 0.002) && near(b.x, 14, 1e-9), 'fell ' + (-b.y).toFixed(3) + ' of ' + (G * 2).toFixed(3));

  [0.2, 0.5, 1].forEach(function (mu) {
    var out = [];
    [-0.015, 0.015].forEach(function (d) {
      var a = Math.atan(mu) + d, w = world({ sleeping: false }), c = Math.cos(a), s = Math.sin(a), b;
      box(w, 0, 0, 300, 2, { a: a, type: 'static', friction: mu });
      b = box(w, -s * 1.5, c * 1.5, 2, 1, { a: a, friction: mu });
      run(w, 10);
      out.push(Math.hypot(b.x + s * 1.5, b.y - c * 1.5), G * (s - mu * c) * 50);
    });
    check('friction ' + mu + ' holds to ' + (Math.atan(mu) * 57.2958).toFixed(1) + ' degrees and no further', out[0] < 0.005 && near(out[2], out[3], 0.02),
          'just under: crept ' + out[0].toFixed(5) + ' in 10 s; just over: slid ' + out[2].toFixed(2) + ' of ' + out[3].toFixed(2));
  });

  w = world(); var a = 0.3;
  box(w, 0, 0, 400, 2, { a: a, type: 'static' });
  b = w.add({ shape: 'circle', r: 0.5, x: -Math.sin(a) * 1.5, y: Math.cos(a) * 1.5, roll: 0 });
  run(w, 3);
  var went = Math.hypot(b.x + Math.sin(a) * 1.5, b.y - Math.cos(a) * 1.5), ought = G * Math.sin(a) / 1.5 * 4.5;
  check('a ball rolls down a slope', near(went, ought, 0.01), went.toFixed(2) + ' of ' + ought.toFixed(2));

  [[0.3, 4], [0.5, 10], [0.8, 10], [1, 10]].forEach(function (c) {
    ['circle', 'box'].forEach(function (shape) {
      var w = world({ sleeping: false }), b, peak = 0, hits = 0, vy;
      ground(w); b = w.add({ shape: shape, r: 0.5, w: 1, h: 1, x: 0, y: 0.5 + c[1], bounce: c[0] });
      for (i = 0; i < 600 && hits < 2; i++) { vy = b.vy; w.step(STEP); if (vy < 0 && b.vy > 0) hits++; if (hits === 1) peak = Math.max(peak, b.y - 0.5); }
      check('a ' + (shape === 'box' ? 'box landing flat' : 'ball') + ', bounce ' + c[0] + ', from ' + c[1], near(peak, c[0] * c[0] * c[1], 0.05) && peak <= c[0] * c[0] * c[1] * 1.0001,
            'back up to ' + peak.toFixed(2) + ' of ' + (c[0] * c[0] * c[1]).toFixed(2));
    });
  });

  w = world({ gravity: [0, 0] });
  a = w.add({ shape: 'circle', r: 0.6, x: -5, y: 0.2, vx: 25, density: 2, bounce: 0.4, friction: 0.5 }); b = w.add({ shape: 'poly', pts: [[-1, -1], [1, -0.6], [0.7, 1], [-0.8, 0.8]], x: 0, y: 0, spin: 2 });
  function sum() { return [a.mass * a.vx + b.mass * b.vx, a.mass * a.vy + b.mass * b.vy, a.inertia * a.w + b.inertia * b.w + a.mass * (a.cx * a.vy - a.cy * a.vx) + b.mass * (b.cx * b.vy - b.cy * b.vx)]; }
  var before = sum(), e0 = energy(w), v0 = a.vx;
  run(w, 1);
  // contacts are made a moment before the two touch, so the blow may land a
  // hair to one side of where it should: say how far
  var after = sum(), off = Math.abs(after[2] - before[2]) / (a.mass * (v0 - a.vx));
  check('what a collision passes on is neither made nor lost', near(after[0], before[0], 1e-9) && Math.abs(after[1]) < 1e-9 && off < 0.03 && energy(w) < e0,
        'momentum ' + pct(after[0], before[0]) + ', the blow ' + off.toFixed(3) + ' to one side, energy ' + pct(energy(w), e0));
});

group('bullets', function () {
  var n = 0, through = 0, deepest = 0, kinds = ['circle', 'box', 'poly', 'capsule', 'compound'];
  [60, 120, 250, 390].forEach(function (v) {
    kinds.forEach(function (shape) {
      [0.5, 0.2].forEach(function (thick) {
        for (var k = 0; k < 24; k++) {
          var w = world({ gravity: [0, 0], sleeping: false });
          box(w, 10, 0, thick, 24, { type: 'static' });
          var b = w.add({ shape: shape, r: 0.4, w: 0.8, h: 0.5, pts: [[-0.4, -0.3], [0.4, -0.3], [0, 0.5]], shapes: [{ w: 0.8, h: 0.3 }, { w: 0.3, h: 0.8, x: 0.3 }],
                          x: -0.031 * k, y: (k % 9) * 0.4 - 1.5, vx: v, vy: (k % 7 - 3) * 5, spin: (k % 5 - 2) * 8, a: k * 0.37, bullet: true, bounce: 0.4 });
          for (var i = 0; i < 40; i++) { w.step(STEP); deepest = Math.max(deepest, b.cx - 10 + thick / 2); if (b.cx > 10) { through++; break; } }
          n++;
        }
      });
    });
  });
  check(n + ' shots at 60 to 390 a second against walls 0.5 and 0.2 thick', through === 0, through + ' went through; the nearest middle came within ' + (-deepest).toFixed(3) + ' of the face');

  // not marked as a bullet, but fast all the same: the ground still stops it
  var w = world(), out = 0;
  box(w, 0, -0.1, 60, 0.2, { type: 'static' });
  for (var i = 0; i < 40; i++) w.add({ shape: kinds[i % 4], r: 0.3, w: 0.7, h: 0.4, pts: [[-0.4, -0.3], [0.4, -0.3], [0, 0.5]], x: i * 1.2 - 24, y: 30 + i % 5, vy: -120, a: i });
  run(w, 3);
  w.bodies.forEach(function (b) { if (b.y < -0.5 && Math.abs(b.x) < 30) out++; });
  check('things that only fall fast stop at a thin floor', out === 0, out + ' fell through');

  w = world({ gravity: [0, 0] });
  var wall = box(w, 10, 0, 0.5, 6, { density: 4 }), ball = w.add({ shape: 'circle', r: 0.4, x: 0, y: 0.7, vx: 90, bullet: true, density: 3 }), p = ball.mass * ball.vx;
  run(w, 0.5);
  check('a wall that can move is hit, not passed', ball.x < wall.x && near(ball.mass * ball.vx + wall.mass * wall.vx, p, 1e-9), 'the wall flies off at ' + wall.vx.toFixed(1));
});

// ===================================================================== joints
group('joints', function () {
  ['rod', 'rope', 'pin'].forEach(function (type) {
    [0.1, 1].forEach(function (amp) {
      var w = world({ sleeping: false }), L = 5, b = w.add({ shape: 'circle', r: 0.2, x: L * Math.sin(amp), y: -L * Math.cos(amp), density: 5 }), t = 0, cross = [], e0, most = -1e9, off = 0;
      w.joint({ type: type, a: b, at: [0, 0] });
      e0 = energy(w);
      for (var i = 0; i < 1500; i++) {
        var x = b.x;
        w.step(STEP); t += STEP;
        if (x > 0 && b.x <= 0) cross.push(t + STEP * b.x / (x - b.x));
        most = Math.max(most, energy(w)); off = Math.max(off, Math.abs(Math.hypot(b.x, b.y) - L));
      }
      // a pin turns the weight with it, which a string does not
      var len = type === 'pin' ? (b.inertia + b.mass * L * L) / (b.mass * L) : L, T = (cross[cross.length - 1] - cross[0]) / (cross.length - 1);
      var ought = 2 * Math.PI * Math.sqrt(len / G) * (1 + amp * amp / 16 + 11 * Math.pow(amp, 4) / 3072);
      check('a pendulum on a ' + type + ', swung ' + amp, near(T, ought, 0.006) && most < e0 + 0.01 && off < 0.005, T.toFixed(4) + ' s of ' + ought.toFixed(4) + ' (' + pct(T, ought) + '), length off by ' + off.toFixed(5));
    });
  });

  var w = world({ gravity: [0, 0], sleeping: false }), b = w.add({ shape: 'circle', r: 0.3, x: 4, y: 0 }), c, j, i, n = 0, t = 0, t0 = 0;
  w.joint({ type: 'spring', a: b, at: [0, 0], length: 3, freq: 2, damp: 0 });
  for (i = 0; i < 600; i++) { var x = b.x; w.step(STEP); if (x > 3 && b.x <= 3) { t = i * STEP; if (!n) t0 = t; n++; } }
  check('a spring of 2 swings a second', near((n - 1) / (t - t0), 2, 0.01), ((n - 1) / (t - t0)).toFixed(3));

  w = world(); ground(w); b = w.add({ shape: 'circle', r: 0.4, x: 3, y: 10 }); w.joint({ type: 'rope', a: b, at: [0, 10], length: 4 });
  var far = 0, slack = 1e9;
  run(w, 6, function () { var d = Math.hypot(b.x, b.y - 10); far = Math.max(far, d); slack = Math.min(slack, d); });
  check('a rope goes slack, and no longer than it is', far < 4.005 && slack < 3.2, 'longest ' + far.toFixed(4) + ' of 4, shortest ' + slack.toFixed(2));

  w = world(); b = []; for (i = 0; i < 5; i++) { b.push(box(w, i + 0.5, 10, 1, 1)); w.joint({ type: 'weld', a: b[i], b: i ? b[i - 1] : null, at: [i, 10] }); }
  run(w, 4);
  check('five blocks welded out from a wall', Math.abs(b[4].y - 10) < 0.03 && b[4].asleep && near(w.joints[0].force, 150, 0.02) && near(w.joints[0].twist, 375, 0.02),
        'tip down ' + (10 - b[4].y).toFixed(4) + ', the root carries ' + w.joints[0].force.toFixed(0) + ' and twists with ' + w.joints[0].twist.toFixed(0));

  w = world(); ground(w); b = box(w, 0, 10, 1, 1); j = w.joint({ type: 'weld', a: b, b: null, at: [0, 10.5], breakForce: 100 });
  var told = null, load = 0;
  w.on('break', function (k, info) { told = [k, info.force]; });
  run(w, 5, function () { if (!j.broken) { load += 0.5; b.force(0, -load); } });
  check('a weld for 100 gives way at 100', near(load + 30, 100, 0.03) && told && told[0] === j && !w.joints.length && b.y < 0.51, 'at ' + (load + 30).toFixed(1));
  // the same tap on the same block, with and without something fast far away
  var held = [false, true].map(function (busy) {
    var w = world({ gravity: [0, 0] }), b = box(w, 0, 0, 1, 1), j = w.joint({ type: 'weld', a: b, at: [0, 0] }), most = 0;
    if (busy) w.add({ shape: 'circle', r: 0.5, x: 500, y: 90, vx: 150 });
    run(w, 0.2); b.push(2, 0);
    run(w, 0.2, function () { most = Math.max(most, j.force); });
    return Math.max(most, j.force);
  });
  check('a blow of 2 pulls with 120, whatever else is going on', near(held[0], 120, 0.02) && near(held[1], 120, 0.02), held[0].toFixed(1) + ' and ' + held[1].toFixed(1));
  w = world(); b = box(w, 2, 10, 4, 0.5); j = w.joint({ type: 'weld', a: b, at: [0, 10], breakForce: 100 });
  run(w, 0.5);
  check('and sooner on the end of a long arm', j.broken, 'weight 60, twist 120');

  w = world(); ground(w); b = box(w, 0, 2, 3, 0.4); c = box(w, 0.8, 2.7, 1, 1); j = w.joint({ type: 'slider', a: b, axis: [0, 1], motor: { speed: 2, force: 400 }, limits: [0, 4] });
  run(w, 1);
  var up = b.y - 2;
  run(w, 3);
  check('a lift goes up at its speed, to its stop, level', near(up, 2, 0.02) && Math.abs(b.y - 6) < 0.005 && Math.abs(b.a) < 1e-6 && Math.abs(c.y - 6.7) < 0.01,
        'after 1 s ' + up.toFixed(3) + ', stopped at ' + (b.y - 2).toFixed(3));

  w = world(); b = box(w, 1.5, 6, 3, 0.3); j = w.joint({ type: 'pin', a: b, at: [0, 6], limits: [-0.6, 0.8] });
  run(w, 4);
  var low = b.a; j.motor = { speed: 3, torque: 600 };
  run(w, 2);
  var high = b.a; j.limits = null;
  run(w, 1);
  check('a flap on a hinge: its stops, then its motor', Math.abs(low + 0.6) < 0.005 && Math.abs(high - 0.8) < 0.005 && near(b.w, 3, 0.01),
        'rests at ' + low.toFixed(3) + ', driven to ' + high.toFixed(3) + ', then turns at ' + b.w.toFixed(2));

  w = world(); ground(w); var plank = box(w, 0, 1.15, 8, 0.3); w.add({ shape: 'poly', pts: [[-0.5, 0], [0.5, 0], [0, 1]], type: 'static' }); w.joint({ type: 'pin', a: plank, at: [0, 1] });
  b = box(w, -3.5, 1.7, 0.8, 0.8); c = box(w, 3.5, 1.7, 0.8, 0.8);
  run(w, 5);
  var level = plank.a, still = plank.asleep;
  w.remove(c);
  run(w, 3);
  var tipped = plank.a, top = 0;
  box(w, 3.4, 11, 1.4, 1.4, { density: 4 });
  run(w, 3, function () { top = Math.max(top, b.y); });
  check('a see-saw: level, then down on one side, then it flings', Math.abs(level) < 0.005 && still && tipped > 0.2 && top > 6, 'level to ' + level.toFixed(4) + ', tipped ' + tipped.toFixed(2) + ', flung to ' + top.toFixed(1));

  w = world(); var prev = null, gap = 0;
  for (i = 0; i < 16; i++) { b = w.add({ shape: 'capsule', w: 0.75, h: 0.18, x: -0.3 - i * 0.6, y: 14, density: 2 }); w.joint({ type: 'pin', a: b, b: prev, at: [-i * 0.6, 14] }); prev = b; }
  c = w.add({ shape: 'circle', r: 1.2, x: -16 * 0.6 - 1, y: 14, density: 6 }); w.joint({ type: 'pin', a: c, b: prev, at: [-16 * 0.6, 14] });
  e(); function e() { run(w, 8, function () { w.joints.forEach(function (j) { var p = j.ends(); gap = Math.max(gap, Math.hypot(p[0] - p[2], p[1] - p[3])); }); }); }
  check('a wrecking ball ' + (c.mass / prev.mass).toFixed(0) + ' times its chain\'s links', gap < 0.1 && finite(w), 'the widest any link opened: ' + gap.toFixed(4));
});

// ==================================================================== packing
group('packing: 150 balls of 0.3 to 3 drawn to a middle', function () {
  [[true, 'round a planet', 7], [true, 'another', 9], [false, 'with nothing at the middle', 7]].forEach(function (c) {
    var R = rng(c[2]), w = world({ gravity: [0, 0] }), l = [], f = [0, 0], i, k, at = -1, worst = 0;
    w.field = function (b) { var d = Math.sqrt(b.x * b.x + b.y * b.y) || 1, g = G * Math.min(1, d); f[0] = -b.x / d * g; f[1] = -b.y / d * g; return f; };
    if (c[0]) w.add({ shape: 'circle', r: 2, type: 'static' });
    for (i = 0; i < 150; i++) {
      var a = R() * 6.283, d = 8 + i * 0.35;
      // with nothing to hold on to the whole ball of them would turn for ever
      l.push(w.add({ shape: 'circle', r: 0.3 + 2.7 * R(), x: Math.cos(a) * d, y: Math.sin(a) * d, friction: 0.4, linearDamp: c[0] ? 0 : 0.5, angularDamp: c[0] ? 0 : 0.5 }));
    }
    run(w, 30, function (n) { if (at < 0 && w.stats.bodies && w.stats.awake === 0) at = n / 60; });
    for (i = 0; i < w.bodies.length; i++) for (k = i + 1; k < w.bodies.length; k++) {
      var p = w.bodies[i], q = w.bodies[k];
      worst = Math.max(worst, (p.r + q.r - Math.hypot(p.x - q.x, p.y - q.y)) / Math.min(p.r, q.r));
    }
    check(c[1], worst < 0.02 && at > 0, 'worst overlap ' + (worst * 100).toFixed(2) + '% of the smaller, at rest after ' + at.toFixed(1) + ' s');
  });

  // one in the thick of it doubles in half a second, as a merge does
  var w = world({ gravity: [0, 0] }), l = [], i, fast = 0;
  w.field = function (b) { var d = Math.sqrt(b.x * b.x + b.y * b.y) || 1; return [-G * b.x / d, -G * b.y / d]; };
  for (i = 0; i < 60; i++) l.push(w.add({ shape: 'circle', r: 0.5 + (i % 5) * 0.2, x: Math.cos(i * 2.4) * (1 + i * 0.15), y: Math.sin(i * 2.4) * (1 + i * 0.15), linearDamp: 0.6 }));
  run(w, 6);
  for (i = 1; i <= 30; i++) { l[20].resize(1 + i / 30); w.step(STEP); fast = Math.max(fast, w.stats.fastest); }
  run(w, 3);
  check('one of them grows to twice its size without a bang', near(l[20].r, 1, 1e-9) && near(l[20].mass, Math.PI, 1e-9) && fast < 6 && w.stats.deepest < 0.02, 'the fastest any was pushed ' + fast.toFixed(2));
});

// ===================================================================== events
group('events', function () {
  var w = world(), n = 0, a, b, log, i;
  ground(w); castle(w); w.on('hit', function () { n++; });
  run(w, 8);
  check('weight is never reported as a blow', n === 0, n + ' hits from a castle just standing');

  w = world({ gravity: [0, 0] }); log = [];
  a = w.add({ shape: 'circle', r: 0.5, x: -5, vx: 20, density: 2, bounce: 0.3 }); b = box(w, 0, 0, 1, 1);
  ['begin', 'hit', 'end'].forEach(function (k) { w.on(k, function (p, q, info) { log.push({ k: k, p: p, q: q, J: info.impulse, v: info.speed, x: info.x, nx: info.nx }); }); });
  run(w, 1);
  check('begin, hit, end, each once and in order', log.map(function (e) { return e.k; }).join() === 'begin,hit,end' && log[0].p === a && log[0].q === b, log.map(function (e) { return e.k; }).join());
  check('the blow is the momentum that changed hands', near(log[1].J, a.mass * (20 - a.vx), 1e-9) && near(log[1].v, 20, 0.01) && near(log[1].x, -0.5, 0.05) && log[1].nx === 1,
        log[1].J.toFixed(4) + ' at ' + log[1].v.toFixed(1) + ' a second; the guess beforehand was ' + log[0].J.toFixed(2));

  w = world({ gravity: [0, 0] }); a = w.add({ shape: 'circle', r: 0.5, x: -5, vx: 40, bullet: true }); n = 0;
  for (i = 0; i < 4; i++) box(w, i * 1.5, 0, 0.2, 3, { data: 'glass' });
  w.on('begin', function (p, q, info) { if (info.impulse > 5) { n++; w.remove(p.data === 'glass' ? p : q); a.vx *= 0.9; } });
  run(w, 0.5);
  check('glass removed at "begin" does not stop the ball', n === 4 && near(a.vx, 40 * Math.pow(0.9, 4), 1e-9) && a.vy === 0 && w.bodies.length === 1, n + ' panes, ' + a.vx.toFixed(3) + ' a second left');

  w = world(); ground(w); box(w, 0, 5, 6, 0.4, { type: 'static', data: 'shelf' }); a = w.add({ shape: 'circle', r: 0.4, x: 0, y: 0.4, vy: 21 });
  w.on('begin', function (p, q) { if ((p.data === 'shelf' || q.data === 'shelf') && a.vy > 0) return false; });
  run(w, 4);
  check('up through a one-way shelf, and down on to it', Math.abs(a.y - 5.6) < 0.01, 'y ' + a.y.toFixed(3));

  w = world({ gravity: [0, 0] }); a = w.add({ shape: 'circle', r: 0.3, x: -5, vx: 200, bullet: true }); log = [];
  var coin = w.add({ shape: 'circle', r: 0.4, x: 0, y: 0.2, sensor: true, type: 'static' }), line = box(w, 4, 0, 0.05, 4, { sensor: true, type: 'static' });
  w.on('begin', function (p, q) { log.push(q === coin ? '+coin' : '+line'); }); w.on('end', function (p, q) { log.push(q === coin ? '-coin' : '-line'); }); w.on('hit', function () { log.push('hit'); });
  run(w, 0.3);
  check('sensors feel a bullet that passes in a sixtieth of a second', log.join(' ') === '+coin -coin +line -line' && a.vx === 200 && line.alive, log.join(' '));

  w = world(); ground(w); log = [];
  w.on('begin', function () { log.push('begin'); }); w.on('end', function () { log.push('end'); });
  a = w.add({ shape: 'compound', shapes: [{ w: 1, h: 1, x: -2 }, { w: 1, h: 1, x: 2 }, { w: 5, h: 0.4, y: 0.7 }], x: 0, y: 1.5 });
  run(w, 2);
  var on = a.touching().length;
  w.remove(a);
  var came = log.filter(function (k) { return k === 'begin'; }).length;
  check('a table with two feet arrives once, and leaves when it is removed', log[0] === 'begin' && log[log.length - 1] === 'end' && log.length === came * 2 && on === 1, log.join());

  // handlers that change the world under its feet
  w = world(); ground(w); frame(w, 3, 3);
  var R = rng(5), snap = w.save(), ran = 0, threw = null;
  function meddle(p, q) {
    var k = R();
    if (++ran > 4000) return;
    if (k < 0.1) w.remove(p.type === 'static' ? q : p); else if (k < 0.2) w.add({ x: R() * 10 - 5, y: 8 + R() * 4, vx: R() * 10 });
    else if (k < 0.25) w.joint({ type: 'rope', a: p, b: q }); else if (k < 0.27) w.load(snap); else if (k < 0.3) w.step(STEP);
    else if (k < 0.35 && q && q.type !== 'static') q.set(R() * 10 - 5, 9); else if (k < 0.4 && q) q.push(R() * 20, 20); else if (k < 0.41) { w.clear(); ground(w); tower(w, 5, 1, 1); }
    else if (k < 0.43) snap = w.save(); else if (k < 0.5) return false;
  }
  ['begin', 'end', 'hit', 'break'].forEach(function (k) { w.on(k, meddle); });
  try { for (i = 0; i < 1500; i++) { w.step(STEP); if (i % 40 === 0) w.add({ shape: 'circle', r: 0.6, x: -20, y: 5, vx: 40, bullet: true }); } } catch (e) { threw = e; }
  check('handlers may add, remove, teleport, join, load and clear', !threw && finite(w), threw ? threw.stack : ran + ' times');

  w = world(); ground(w); box(w, 0, 0.8, 1, 1); n = 0;
  w.on('begin', function () { throw new Error('mine'); });
  for (i = 0; i < 30; i++) try { w.step(STEP); } catch (e) { n++; }
  check('a handler that throws is heard, and the world goes on', n === 1 && Math.abs(w.bodies[1].y - 0.5) < 0.01);
});

group('riding, belts, waking', function () {
  var w = world(), a, b, c;
  ground(w); box(w, 0, 0.5, 40, 1, { type: 'static', belt: 3 }); b = box(w, 0, 1.5, 1, 1);
  run(w, 2);
  check('a belt carries things at its speed', near(b.vx, 3, 0.01), b.vx.toFixed(3));
  w = world(); ground(w); a = box(w, 0, 3, 4, 0.4, { type: 'kinematic', vx: 2 }); b = box(w, 0.5, 3.7, 1, 1);
  run(w, 2);
  check('a moving platform carries its rider', near(a.x, 4, 1e-6) && Math.abs(b.x - a.x - 0.5) < 0.15, 'rider at ' + (b.x - a.x).toFixed(3) + ' of 0.5');
  a.moveTo(0, 5, 0.3, 1); run(w, 1); a.vx = a.vy = a.w = 0;
  check('moveTo arrives', Math.abs(a.x) < 1e-6 && Math.abs(a.y - 5) < 1e-6 && Math.abs(a.a - 0.3) < 1e-6);
  w = world(); ground(w); a = box(w, 0, 0.5, 4, 1, { type: 'static' }); b = box(w, 0, 1.5, 1, 1); c = box(w, 9, 0.5, 1, 1);
  run(w, 2);
  var slept = b.asleep && c.asleep;
  w.remove(a);
  check('taking a support away wakes what stood on it, and nothing else', slept && !b.asleep && c.asleep);
  run(w, 2);
  check('and it falls', Math.abs(b.y - 0.5) < 0.01);
  run(w, 1); w.gravity = [0, 5]; run(w, 1);
  check('turning gravity over wakes everything', b.y > 1 && c.y > 1);
  w = world(); a = box(w, 0, 5, 1, 1, { asleep: true }); run(w, 1);
  var hung = a.y;
  w.add({ shape: 'circle', r: 0.3, x: 0, y: 8 }); run(w, 1);
  check('added asleep, it hangs there until it is touched', hung === 5 && a.y < 4);
  // a box pushed along a floor laid in tiles
  w = world(); for (var i = 0; i < 30; i++) box(w, i, -0.5, 1, 1, { type: 'static', friction: 0 });
  b = box(w, 1, 0.5, 1.5, 1, { vx: 8, friction: 0 }); var top = 0;
  run(w, 2.5, function () { top = Math.max(top, b.y); });
  check('a box slides over the joins of a tiled floor', near(b.vx, 8, 0.01) && top < 0.51, 'still at ' + b.vx.toFixed(3) + ', hopped ' + (top - 0.5).toFixed(4));
});

// ================================================================ the crash
group('the castle comes down', function () {
  var w = world(), l, at = -1, deep = 0, e, e0, rise = 0, most, hits = 0, i;
  ground(w); l = castle(w); w.settle(); w.step(STEP);
  var from = poses(l);
  w.add(BALL); w.on('hit', function () { hits++; });
  e = e0 = most = energy(w);
  for (i = 0; i < 900; i++) {
    w.step(STEP);
    var now = energy(w);
    if (now > e) rise += now - e;
    e = now; most = Math.max(most, e); deep = Math.max(deep, w.stats.deepest);
    if (at < 0 && w.stats.awake === 0) at = i / 60;
  }
  var moved = 0;
  l.forEach(function (b, i) { if (Math.hypot(b.x - from[i][0], b.y - from[i][1]) > 1) moved++; });
  check('it is wrecked', moved > 40, moved + ' of ' + l.length + ' pieces thrown down, ' + hits + ' blows');
  check('and comes to rest', at > 0, 'after ' + at.toFixed(1) + ' s');
  check('nothing sinks far into anything', deep < 0.3, 'at the worst moment ' + deep.toFixed(3));
  check('its energy only runs down', most <= e0 * 1.0001 && rise < e0 * 0.003, e0.toFixed(0) + ' to ' + e.toFixed(0) + ', put back by mending overlaps ' + (rise / e0 * 100).toFixed(3) + '%');
});

group('a heap of 300', function () {
  var R = rng(3), w = world(), kinds = ['box', 'circle', 'capsule', 'poly', 'compound'], i, at = -1, e, e0, most, rise = 0, out = 0;
  ground(w); walls(w, 12);
  for (i = 0; i < 300; i++) {
    var s = 0.5 + R();
    w.add({ shape: kinds[i % 5], w: s * 1.4, h: s, r: s * 0.5, pts: [[-s * 0.6, -s * 0.4], [s * 0.6, -s * 0.5], [s * 0.4, s * 0.4], [-s * 0.2, s * 0.6]],
            shapes: [{ w: s * 1.4, h: s * 0.4 }, { w: s * 0.4, h: s, x: s * 0.5, y: s * 0.5 }], x: -9.6 + (i % 8) * 2.7 + R() * 0.2, y: 3 + Math.floor(i / 8) * 2.8, a: R() * 6, friction: 0.5 });
  }
  e = e0 = most = energy(w);
  for (i = 0; i < 1500; i++) { w.step(STEP); var now = energy(w); if (now > e) rise += now - e; e = now; most = Math.max(most, e); if (at < 0 && w.stats.awake === 0) at = i / 60; }
  w.bodies.forEach(function (b) { if (b.type === 'dynamic' && (Math.abs(b.x) > 12 || b.y < 0)) out++; });
  check('nothing explodes, nothing escapes', finite(w) && out === 0, 'deepest at the end ' + w.stats.deepest.toFixed(4));
  check('its energy only runs down', most <= e0 * 1.0001 && rise < e0 * 0.003, 'put back by mending overlaps ' + (rise / e0 * 100).toFixed(3) + '%');
  check('it comes to rest', at > 0, 'after ' + at.toFixed(1) + ' s');

  // made inside one another on purpose, and hooked together
  w = world(); ground(w); walls(w, 6); R = rng(60); at = -1;
  for (i = 0; i < 60; i++) { s = 0.8 + R() * 0.6; w.add({ shape: 'compound', shapes: [{ w: s * 1.4, h: s * 0.4 }, { w: s * 0.4, h: s, x: s * 0.5, y: s * 0.5 }], x: (R() - 0.5) * 8, y: 1 + i * 0.2, a: R() * 6 }); }
  run(w, 25, function (n) { if (at < 0 && w.stats.bodies && w.stats.awake === 0) at = n / 60; });
  check('sixty hooks made inside one another calm down too', finite(w) && at > 0, 'after ' + at.toFixed(1) + ' s');
});

// ======================================================================= time
/* the same little drama for everyone who is asked to play it */
function drama(steps) {
  var w = world(), prev = null, i, b, out = [];
  ground(w); frame(w, 3, 3);
  for (i = 0; i < 6; i++) { b = w.add({ shape: 'capsule', w: 0.7, h: 0.2, x: -9 + i * 0.5, y: 9 }); w.joint({ type: 'pin', a: b, b: prev, at: [-9.25 + i * 0.5, 9] }); prev = b; }
  w.add({ shape: 'circle', r: 0.7, x: -14, y: 3, vx: 38, vy: 6, density: 3, bullet: true, bounce: 0.3 });
  for (i = 1; i <= steps; i++) { w.step(STEP); if (i % 30 === 0) out.push(w.hash()); }
  return out.join();
}

/* one of the many things a game might do between two steps */
function meddle(w, R) {
  var l = w.bodies, dyn = l.filter(function (b) { return b.type === 'dynamic'; }), b = dyn[Math.floor(R() * dyn.length)], c = l[Math.floor(R() * l.length)], k = Math.floor(R() * 15), s = 0.4 + R(), j;
  if (k < 3) w.add({ shape: ['box', 'circle', 'capsule', 'poly', 'compound', 'box'][Math.floor(R() * 6)], w: s * 1.5, h: s, r: s * 0.6, pts: [[-s * 0.6, -s * 0.4], [s * 0.6, -s * 0.5], [s * 0.4, s * 0.4], [-s * 0.2, s * 0.6]],
                     shapes: [{ w: s * 1.4, h: s * 0.4 }, { shape: 'circle', r: s * 0.4, x: s * 0.5, y: s * 0.5 }], x: (R() - 0.5) * 20, y: 4 + R() * 14, a: R() * 6, vx: (R() - 0.5) * 40, vy: (R() - 0.5) * 20,
                     spin: (R() - 0.5) * 10, bullet: R() < 0.2, sensor: R() < 0.08, bounce: R() * 0.8, linearDamp: R() < 0.3 ? R() : 0, fixedAngle: R() < 0.05 });
  else if (k === 3 && b) w.remove(b);
  else if (k === 4 && b && c && b !== c) w.joint({ type: ['pin', 'weld', 'slider', 'rope', 'rod', 'spring'][Math.floor(R() * 6)], a: b, b: R() < 0.3 ? null : c, at: [b.x, b.y + 0.3], to: R() < 0.5 ? [c.x, c.y] : undefined,
                     breakForce: R() < 0.5 ? 400 + R() * 4000 : 0, motor: R() < 0.3 ? { speed: R() * 6 - 3, torque: R() * 80 } : null,
                     limits: R() < 0.3 ? [-R(), R()] : null, axis: [R() - 0.5, R() - 0.5], freq: R() < 0.2 ? 1 + R() * 5 : undefined });
  else if (k === 5 && b) b.push((R() - 0.5) * 60 * b.mass, R() * 30 * b.mass, b.x + R() - 0.5, b.y + R() - 0.5);
  else if (k === 6 && b) b.set(b.x, b.y + R() * 3, R() * 3);
  else if (k === 7 && b) b.resize(0.6 + R() * 0.9);
  else if (k === 8 && b) b.setType(R() < 0.4 ? 'kinematic' : 'static');
  else if (k === 9 && c.type !== 'dynamic' && c.id > 3) c.setType('dynamic');
  else if (k === 10 && b) { b.vx = R() * 20 - 10; b.w = R() * 8 - 4; }
  else if (k === 11 && w.joints.length) w.remove(w.joints[Math.floor(R() * w.joints.length)]);
  else if (k === 12 && w.joints.length) { j = w.joints[Math.floor(R() * w.joints.length)]; j.length = 1 + R() * 3; if (j.motor) j.motor.speed = R() * 8 - 4; }
  else if (k === 13) { if (R() < 0.3) w.gravity = [R() * 10 - 5, -30 + R() * 10]; if (b) b.force(R() * 500, R() * 900); w.blast(R() * 20 - 10, R() * 4, 5, R() * 20); }
  else if (k === 14) w.settle(40);
}

group('time: the same again, to the last bit', function () {
  var a = drama(180), b = drama(180), c = drama(180);
  check('three runs are one run', a === b && b === c, a.split(',').slice(-1)[0]);
  // the interpreter, and each of the compilers it hands over to
  ['--jitless', '--always-sparkplug', '--no-opt'].forEach(function (flag) {
    var got = child.execFileSync(process.execPath, [flag, __filename, '--drama'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
    check('node ' + flag + ' plays it the same', got === a);
  });

  /* Worlds with everything in them, meddled with at random.  At random moments:
     keep the state, go on for a second or so writing down a fingerprint of
     every step and every event, come back, and do it all again.  Twice. */
  var rewinds = 0, wrong = 0, bad = 0, steps = 0;
  for (var seed = 1; seed <= 10; seed++) {
    var w = world(), R = rng(seed), heard = 0, i, k, n, r;
    ground(w); walls(w, 15); frame(w, 3, 3);
    var hear = function (v) { heard = Math.imul(heard ^ Math.round(v * 1e6), 16777619) >>> 0; };
    w.on('begin', function (p, q, e) { hear(p.id * 7 + q.id * 13 + e.speed + e.x); if (p.id % 23 === 0 && e.speed > 8 && p.type === 'dynamic') w.remove(p); if (p.id % 31 === 0) return false; });
    w.on('hit', function (p, q, e) {
      hear(p.id * 3 + q.id * 5 + e.impulse + e.speed + e.y);
      if (e.impulse > 90 && q.type === 'dynamic' && q.id % 5 === 0) { w.remove(q); w.add({ shape: 'circle', r: 0.3, x: q.x, y: q.y + 0.5, vx: 3 }); }
    });
    w.on('end', function (p, q, e) { hear(p.id * 11 + q.id * 17 + e.x); });
    w.on('break', function (j, e) { hear(j.id + e.force); });
    var play = function (k) { if (R() < 0.3) meddle(w, R); w.step(k % 7 === 3 ? 1 / 120 : STEP); return w.hash() + ':' + heard; };
    for (i = 0; i < 500; i++) {
      if (R() < 0.012) {
        var s = w.save(), at = R.at(), was = heard, first = [];
        n = 20 + Math.floor(rng(seed * 31 + i)() * 60);
        for (k = 0; k < n; k++) first.push(play(k));
        for (r = 0; r < 2; r++) {
          w.load(s); R.at(at); heard = was; rewinds++;
          for (k = 0; k < n; k++) if (play(k) !== first[k]) { wrong++; console.log('        seed ' + seed + ' step ' + i + ': differs ' + k + ' steps on'); break; }
        }
        w.load(s); R.at(at); heard = was; R();
      }
      if (R() < 0.15) meddle(w, R);
      w.step(STEP); steps++;
      if (!finite(w)) { bad++; break; }
    }
  }
  check('save, go on, load, go on again', rewinds > 30 && wrong === 0, rewinds + ' rewinds at random moments of ' + steps + ' steps, ' + wrong + ' differed');
  check('and no number went bad', bad === 0);

  // a removed body comes back as itself; one added since is gone
  var w2 = world(), t, j, u;
  ground(w2); t = box(w2, 0, 3, 1, 1, { data: 'me' }); j = w2.joint({ type: 'rope', a: t, at: [0, 6] });
  run(w2, 0.5);
  var snap = w2.save(), y = t.y;
  w2.remove(t); u = w2.add({ x: 4, y: 4 });
  run(w2, 0.5);
  w2.load(snap);
  check('what was removed is back, itself, and what was added is gone', t.alive && w2.bodies[1] === t && t.data === 'me' && t.y === y && !u.alive && j.alive && !j.broken && w2.joints[0] === j);

  var src = SOURCE.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/.*$/gm, '');
  var odd = src.match(/Math\.(random|sin|cos|tan|asin|acos|atan2?|pow|exp|log\w*|hypot|cbrt|sinh|cosh|tanh|fround)|\bDate\b|performance|new (Map|Set|WeakMap)\b|for \((var )?\w+ in /g);
  check('nothing in the source that could differ from one browser to the next', !odd, odd ? odd.join() : '');
});

// ===================================================================== asking
group('asking and aiming', function () {
  var w = world(), a, b, c, t, h;
  ground(w); a = box(w, 5, 1, 2, 2, { type: 'static' }); b = w.add({ shape: 'circle', r: 1, x: 10, y: 1, type: 'static' }); c = w.add({ shape: 'capsule', w: 3, h: 1, x: 15, y: 1, type: 'static' });
  var s = box(w, 2, 1, 1, 1, { sensor: true, type: 'static' }); t = w.add({ shape: 'poly', pts: [[0, 0], [2, 0], [0, 2]], x: 20, y: 0, type: 'static' });
  h = w.ray(0, 1, 30, 1);
  check('a ray stops at the first solid thing', h.body === a && h.x === 4 && h.nx === -1 && near(h.t, 4 / 30, 1e-9));
  h = w.ray(0, 1, 30, 1, function (q) { return q !== a && !q.sensor; });
  check('a filter looks past things', h.body === b && near(h.x, 9, 1e-9));
  check('and can ask for sensors', w.ray(0, 1, 30, 1, function () { return true; }).body === s);
  h = w.ray(21.5, 5, 21.5, 0);
  check('a slope, its normal', h.body === t && near(h.y, 0.5, 1e-9) && near(h.nx, Math.SQRT1_2, 1e-9));
  check('the round end of a capsule', near(w.ray(12, 1, 30, 1).x, 13.5, 1e-9) && near(w.ray(15, 5, 15, -5).y, 1.5, 1e-9));
  check('from inside, and into thin air', w.ray(5, 1, 5, 1.5) === null && w.ray(0, 8, 30, 8) === null);
  check('what is at a point', w.at(10.9, 1)[0] === b && !w.at(10.9, 1.9).length && !w.at(13.55, 1.45).length && w.at(20.5, 0.5)[0] === t && !w.at(21.5, 1.5).length);
  check('what is in a rectangle', w.box(4, 0.5, 11, 1.5).length === 2 && !w.box(10.8, 1.8, 11, 2).length && !w.box(21.2, 1.2, 22, 2).length && w.box(-9, -9, 30, 9).length === w.bodies.length);
  void c;

  [['a throw', {}, { x: -20, y: 2, vx: 35, vy: 22, r: 0.8 }], ['with drag', {}, { x: -20, y: 2, vx: 35, vy: 22, r: 0.5, linearDamp: 0.5 }],
   ['an orbit', { gravity: [0, 0], field: function (b) { var d = Math.sqrt(b.x * b.x + b.y * b.y) || 1; return [-G * b.x / d, -G * b.y / d]; } }, { x: 0, y: 15, vx: 18, vy: 0, r: 0.6 }]].forEach(function (k) {
    var w = world(k[1]), p = w.flight(k[2], 3), o = { shape: 'circle' }, f, miss = 0;
    for (f in k[2]) o[f] = k[2][f];
    var b = w.add(o);
    for (var i = 0; i < 180; i++) { w.step(STEP); miss = Math.max(miss, Math.abs(b.x - p[i * 2]), Math.abs(b.y - p[i * 2 + 1])); }
    check('the aim is where it goes: ' + k[0], p.length === 360 && miss < 1e-9, 'off by ' + miss + ' after 3 s');
  });

  w = world({ gravity: [0, 0] }); a = box(w, 3, 0, 1, 1); b = box(w, -5, 0, 1, 1); c = box(w, 30, 0, 1, 1);
  var hit = w.blast(0, 0, 8, 20);
  check('a blast pushes outwards, less with distance', hit.length === 2 && a.vx > 0 && b.vx < 0 && a.vx > -b.vx && c.vx === 0, a.vx.toFixed(2) + ' and ' + b.vx.toFixed(2));

  w = world(); a = box(w, 0, 50, 1, 1, { vx: 30, spin: 3 });
  w.step(STEP); var was = [a.x, a.y, a.a]; w.step(STEP);
  var mid = a.between(0.5);
  check('between two steps, for drawing', a.between(0).every(function (v, i) { return Math.abs(v - was[i]) < 1e-12; }) && near(mid[0], (was[0] + a.x) / 2, 1e-9) && a.between(1)[1] === a.y);
});

group('rubbish in', function () {
  var junk = [undefined, null, NaN, Infinity, -Infinity, 0, -1, '', 'x', '5', {}, [], [NaN], [[1]], [[0, 0], [1, 1]], [[0, 0], [0, 0], [0, 0]], [[0, 0], [1, 0], [2, 0]], true, function () {}, 1e300, -1e300, 1e-300, 'toString'];
  var tries = 0, bad = [], w = world(), i;
  function attempt(what, fn) { tries++; try { if (fn() === false) bad.push(what + ' left a bad number'); } catch (e) { bad.push(what + ' threw ' + e.message); } }
  ['box', 'circle', 'poly', 'capsule', 'compound', undefined].forEach(function (shape) {
    ['shape', 'w', 'h', 'r', 'pts', 'shapes', 'x', 'y', 'a', 'vx', 'vy', 'spin', 'type', 'density', 'mass', 'friction', 'bounce', 'roll', 'linearDamp', 'angularDamp',
     'gravityScale', 'group', 'mask', 'sensor', 'bullet', 'fixedAngle', 'round', 'belt', 'asleep', 'data'].forEach(function (k) {
      junk.forEach(function (j) {
        attempt('add ' + shape + ' ' + k + ': ' + String(j), function () {
          var v = world(), o = { shape: shape, w: 1, h: 1, r: 0.5, pts: [[0, 0], [1, 0], [0, 1]], shapes: [{ w: 1, h: 1 }, { shape: 'circle', r: 0.4, x: 1 }], x: 0, y: 1 }, b;
          o[k] = j; ground(v); b = v.add(o);
          v.step(STEP); b.push(1, 1); b.resize(1.5); v.step(STEP); v.step(STEP);
          return finite(v);
        });
      });
    });
  });
  ground(w);
  junk.forEach(function (j) {
    ['set', 'push', 'force', 'spin', 'torque', 'moveTo', 'resize', 'setType', 'point', 'local', 'between'].forEach(function (m) {
      attempt('b.' + m + '(' + String(j) + ')', function () {
        var b = w.add({ x: 20, y: 5 });
        b[m](j, j, j, j); w.step(STEP);
        var ok = finite(w);
        w.remove(b);
        return ok;
      });
    });
    ['x', 'y', 'a', 'vx', 'vy', 'w', 'friction', 'bounce', 'roll', 'belt', 'linearDamp', 'angularDamp', 'gravityScale', 'group', 'mask', 'sensor', 'bullet'].forEach(function (f) {
      attempt('b.' + f + ' = ' + String(j), function () {
        var b = w.add({ x: 20, y: 0.6, vx: 3, vy: -5 });
        w.step(STEP); b[f] = j; run(w, 0.2);
        var ok = finite(w);
        w.remove(b);
        return ok;
      });
    });
    ['length', 'freq', 'damp', 'motor', 'limits', 'breakForce', 'breakTorque', 'on', 'collide'].forEach(function (f) {
      ['pin', 'weld', 'slider', 'rope', 'rod', 'spring'].forEach(function (type) {
        attempt(type + '.' + f + ' = ' + String(j), function () {
          var a = w.add({ x: 20, y: 5, vx: 4 }), b = w.add({ x: 22, y: 5 }), q = w.joint({ type: type, a: a, b: b, at: [21, 5], freq: 2 });
          w.step(STEP); q[f] = j; run(w, 0.1);
          var ok = finite(w);
          w.remove(a); w.remove(b);
          return ok;
        });
      });
    });
    ['pin', 'weld', 'slider', 'rope', 'rod', 'spring', j].forEach(function (type) {
      ['a', 'b', 'at', 'to', 'axis', 'motor', 'limits', 'length', 'freq', 'damp', 'breakForce', 'breakTorque', 'collide'].forEach(function (k) {
        attempt('joint ' + String(type) + ' ' + k + ': ' + String(j), function () {
          var a = w.add({ x: 30, y: 6 }), b = w.add({ x: 32, y: 6 }), o = { type: type, a: a, b: b, at: [31, 6] }, q;
          o[k] = j; q = w.joint(o);
          w.step(STEP); w.step(STEP); q.ends(); q.travel();
          var ok = finite(w);
          w.remove(q); w.remove(q); w.remove(a); w.remove(b);
          return ok;
        });
      });
    });
    attempt('the world and ' + String(j), function () {
      w.add(j); w.remove(j); w.step(j); w.on(j, j); w.on('hit', j); w.off(j, j);
      w.ray(j, j, j, j, null); w.ray(0, 0, j, 1); w.at(j, j); w.box(j, j, j, j); w.blast(j, j, j, j); w.load(j); w.flight(j, j, j, j); w.settle(j); w.joint(j);
      w.gravity = j; w.step(STEP); w.gravity = [j, j]; w.step(STEP); w.gravity = [0, -30]; w.iterations = j; w.step(STEP); w.iterations = 10; w.posIterations = j; w.step(STEP); w.posIterations = 3;
      new PK.Phys2D(j).step(STEP);
      for (i = w.bodies.length - 1; i > 0; i--) w.remove(w.bodies[i]);
      return finite(w);
    });
  });
  check(tries + ' tries', bad.length === 0, bad.slice(0, 5).join('; '));
});

// ====================================================================== speed
/* The machine this runs on may be doing other things.  The same world does the
   same work every time, so each step's cost is the least it took in several
   goes; the median shows what the noise was like. */
function cost(build, steps, rounds, o) {
  var best = [], all = [], r, i, w;
  for (r = 0; r < rounds; r++) {
    w = world(o); ground(w); build(w);
    for (i = 0; i < steps; i++) {
      var t = process.hrtime.bigint();
      w.step(STEP);
      t = Number(process.hrtime.bigint() - t) / 1e6;
      all.push(t); best[i] = r ? Math.min(best[i], t) : t;
    }
  }
  all.sort(function (a, b) { return a - b; });
  return { mean: best.reduce(function (a, b) { return a + b; }, 0) / steps, worst: Math.max.apply(null, best), median: all[all.length >> 1], w: w };
}

group('speed', function () {
  function say(c) { return c.mean.toFixed(2) + ' ms a step, the worst step ' + c.worst.toFixed(2) + ' (median with the noise ' + c.median.toFixed(2) + ')'; }
  var c = cost(function (w) { castle(w); var l = pyramid(w, 6); l.forEach(function (b) { b.x += 20; }); }, 200, 8, { sleeping: false });
  check(c.w.stats.awake + ' awake, ' + c.w.stats.contacts + ' contacts', c.w.stats.awake >= 120 && c.mean < 2.5, say(c));
  c = cost(function (w) { castle(w); w.settle(); w.add({ shape: 'circle', r: 0.8, x: -14, y: 6, vx: 55, vy: 4, density: 4, bullet: true }); }, 240, 10);
  check('the castle coming down', c.mean < 2.5 && c.worst < 8, say(c));
  c = cost(function (w) {
    var f = [0, 0];
    w.gravity = [0, 0]; w.field = function (b) { var d = Math.sqrt(b.x * b.x + b.y * b.y) || 1; f[0] = -G * b.x / d; f[1] = -G * b.y / d; return f; };
    for (var i = 0; i < 150; i++) w.add({ shape: 'circle', r: 0.3 + (i * 7 % 28) * 0.1, x: Math.cos(i * 2.4) * (8 + i * 0.3), y: 60 + Math.sin(i * 2.4) * (8 + i * 0.3), linearDamp: 0.3 });
  }, 400, 5, { sleeping: false });
  check('150 balls packing', c.mean < 2.5, say(c));
  c = cost(function (w) { castle(w); w.settle(); }, 300, 4);
  check('the castle asleep', c.mean < 0.1, say(c));
});

if (only === '--drama') console.log(drama(180));
else {
  console.log('\n' + passed + ' passed, ' + failed + ' failed');
  process.exitCode = Math.min(failed, 99);
}
