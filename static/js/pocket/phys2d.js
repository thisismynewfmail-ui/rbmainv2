/* POCKET WORLDS -- the physics of flat things.

   Blocks that stack and stay stacked, and come down with weight when they are
   hit; balls that pack; hinges, ropes, springs, see-saws, wrecking balls.  Two
   dimensions, y up, angles in radians anticlockwise, sizes in world units (it
   is tuned for things from about 0.2 to 20 across and gravity of 10 to 60).

     var w = new PK.Phys2D({gravity: [0, -30]});
     w.add({shape: 'box', w: 60, h: 2, x: 0, y: -1, type: 'static'});
     var b = w.add({shape: 'box', w: 2, h: 1, x: 0, y: 0.5, data: mesh});
     w.settle();                            // once, when it is all built
     w.step(1 / 60);                        // always the same length, please
     mesh.at(b.x, b.y, 0).turn(0, 0, b.a);

   The same calls give the same world, bit for bit, on every phone: there is
   no chance in here, no clock, and the only arithmetic used is the kind every
   browser must do alike (so not Math.sin).  w.save() keeps everything there
   is to know and w.load() puts it back, so time can run backwards and the
   same launch lands the same way again.

   THE WORLD   new PK.Phys2D({gravity: [0, -30], iterations: 10,
                              posIterations: 3, sleeping: true, field, filter})
     iterations   small steps to a sixtieth of a second.  6 is cheaper and
                  nearly as good, 16 is for a tower of thirty
     w.add({...}) -> body         w.joint({...}) -> joint
     w.remove(body or joint)      w.clear()        (loop over a copy of w.bodies
                                  if you remove as you go)
     w.settle()                   work out who carries what before the first
                                  step, so that what is built starts out standing
                                  and asleep.  Gives back a list of the bodies
                                  nothing holds up: [] is a sound castle
     w.step(dt)                   1/60 or 1/120, whichever, but keep to it
     w.gravity = [0, -30]         may be changed while it runs
     w.field = function (b) { return [ax, ay]; }    an acceleration of its own
                                  for each body, on top of gravity (which can
                                  be [0, 0]): planets, wind, currents
     w.filter = function (a, b) { return false; }   asked once when two things
                                  come near each other: false, and they pass
     w.save() -> snapshot         w.load(snapshot), as often as you like.  Bodies
                                  removed since are back, the same objects; ones
                                  added since are gone (.alive false).  .data is
                                  yours to look after
     w.bodies, w.joints           lists to read
     w.stats                      {bodies, awake, pairs, contacts, joints,
                                  deepest, fastest}: awake 0 is all at rest

   A BODY      w.add({shape: 'box', w: 2, h: 1, x: 0, y: 5, a: 0, ...})
     'box'       w, h, and round: how much its corners are rounded off
     'circle'    r
     'capsule'   w, h: a box with round ends, lying or standing
     'poly'      pts: [[x, y], ...] in any order; hollows are filled in
     'compound'  shapes: [{shape..., x, y, a, density}, ...]
     type         'dynamic' | 'static' | 'kinematic' (goes where its speed
                  takes it, pushes everything, and nothing pushes it)
     density 1 (or mass)   friction 0.6   bounce 0.05   roll 0.01 (how unwilling
     round things are to roll)   linearDamp 0   angularDamp 0
     gravityScale 1   fixedAngle   vx, vy, spin   belt (its surface runs, like
     a conveyor's)   asleep: true (hangs there until something touches it)
     bullet: true   never goes through a thin thing, however fast
     sensor: true   feels, but does not touch
     group, mask    bits; two meet if each one's mask has the other's group
     data           yours

     b.x b.y b.a    where the shape's own origin is, and its angle
     b.vx b.vy b.w  speeds, w being the spin; all six can be written too
     b.cx b.cy      the centre of mass
     b.mass b.asleep b.alive b.data b.r (circles) b.size
     b.set(x, y, a)        put it there       b.wake()
     b.push(ix, iy, px, py)     an impulse, at a point of the world
     b.force(fx, fy, px, py)    a force, for the next step
     b.spin(j)   b.torque(t)    the same two, turning
     b.moveTo(x, y, a, dt)      (kinematic, before each step) be there in dt
                                seconds, carrying along whatever rides on it
     b.resize(k)           k times the size it was made; b.setType(type)
     b.point(lx, ly)       a point of its own, in the world; b.local(x, y) back
     b.between(k)          [x, y, a] between the last step (0) and this (1)
     b.touching()          the bodies it touches

   A JOINT     w.joint({type, a: body, b: body or null (the world), at: [x, y]})
     'pin'     a hinge at a point.  motor: {speed, torque}, limits: [lo, hi]
               (angles from how it was made), freq + damp: springs back
     'weld'    stuck fast at a point; freq + damp make it bendy
     'slider'  a slides along axis: [1, 0] of b.  motor: {speed, force},
               limits: [lo, hi], freq + damp
     'rope'    never further apart than length (now, if not given)
     'rod'     always length apart      'spring'  freq 3, damp 0.3, length
               these three run from a point of a (at) to a point of b (to);
               left out, the middle.  With b null one point is enough: it is
               the world's
     breakForce, breakTorque   it snaps: j.broken, and 'break' is told.  A body
                    hanging still pulls with mass * gravity; a blow of so much
                    momentum pulls with sixty times that
     collide        whether the two still bump into each other (rope, rod and
                    spring: yes; the rest: no)
     Change j.motor, j.limits, j.length or j.on while it runs.  j.force is what
     it carried in the last step; j.travel() how far it has turned or slid;
     j.ends() is [x, y, x, y], to draw it.

   EVENTS      w.on(name, fn) gives back a function that takes it off again.
     A handler may add, remove, push, set, save, load -- anything but step.
     What it adds or removes takes effect as soon as every handler has been
     told.  info is {impulse, speed, x, y, nx, ny} with the normal from a to b;
     it is used again for the next event, so copy what you keep.
     'begin' (a, b, info)   two things meet, before the blow has been worked
               out: info.speed is how fast, info.impulse a guess at how hard.
               Remove one here and the other flies on as if it had never been
               there (glass); return false and they pass through each other
               this once
     'hit' (a, b, info)     after: info.impulse is the momentum the blow really
               passed on.  Weight resting on a thing is not a blow and is never
               reported, nor is one softer than w.hitMin (1)
     'end' (a, b, info)     they part (or one of them was removed)
     'break' (joint, info)  info is {force, x, y}

   ASKING      w.ray(x0, y0, x1, y1, filter) -> {body, x, y, nx, ny, t} or null
     w.at(x, y) -> bodies there       w.box(x0, y0, x1, y1) -> bodies in it
     filter: function (body) { return false to look past it }.  Without one a
     ray looks past sensors.  One that starts inside a thing does not see it

   ALSO        w.flight(o, seconds)   the path [x, y, x, y...], a point a step,
                                  that a body {x, y, vx, vy, r, linearDamp,
                                  gravityScale} will really take: for aiming
     w.blast(x, y, r, impulse, filter)      push everything outwards, hardest in
                                  the middle; gives back what it pushed
     w.wakeAll()   w.hash()       a fingerprint of the state
     w.draw(ctx, scale, ox, oy)   lines on a 2D canvas, for finding out why

   tools/pocket/phystests.js checks all of this.                            */
(function (global) {
  'use strict';
  var PK = global.PK = global.PK || {};
  var sqrt = Math.sqrt, floor = Math.floor, PI = Math.PI;

  // =========================================================== the measures
  var SKIN = 0.01;       // surfaces this near each other are touching
  var GRAZE = 0.01;      // corners that overlap by less than this pass by
  var SLOP = 0.001;      // an overlap not worth mending
  var SLACK = 0.002;     // a loaded contact may lift this far and still hold
  var MEND = 0.3;        // how much of an overlap one position pass takes out
  var PUSH = 4;          // the fastest an overlap is undone, units a second
  var BOUNCE = 1;        // slower meetings than this do not bounce
  var JOLT = 0.7;        // faster than this, it is a blow and not a load
  var CALM = 0.05;       // slower than this (at the rim) is standing still
  var NAP = 0.5;         // and this long of that is sleep
  var RUSH = 0.25;       // still this far out, in speed, after a sweep: sweep again
  var AGAIN = 8;         // but no more often than this
  var LONG = 0.021;      // look for what touches what at least this often

  var STATIC = 0, KINEMATIC = 1, DYNAMIC = 2;
  var KINDS = { 'static': STATIC, kinematic: KINEMATIC, dynamic: DYNAMIC };
  var NAMES = ['static', 'kinematic', 'dynamic'];

  function ok(v) { return typeof v === 'number' && v > -1e9 && v < 1e9; }      // a number, and a sane one
  function num(v, d) { return ok(v) ? v : d; }
  function lim(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function max(a, b) { return a > b ? a : b; }
  function list(out) { return out && typeof out === 'object' ? out : []; }       // the caller's own, or a new one

  /* Cosine and sine.  Math.sin may differ in its last digit from one browser
     to the next, and one digit is all it takes for the same launch to end
     differently; plus and times may not. */
  var CSN = new Float64Array(2);
  function turn(a) {
    var k = floor(a * 0.6366197723675814 + 0.5);
    var r = (a - k * 1.5707963267341256) - k * 6.077100506506192e-11, z = r * r;
    var s = r + r * z * (-1.66666666666666324348e-01 + z * (8.33333333332248946124e-03 + z * (-1.98412698298579493134e-04 +
            z * (2.75573137070700676789e-06 + z * (-2.50507602534068634195e-08 + z * 1.58969099521155010221e-10)))));
    var c = 1 - 0.5 * z + z * z * (4.16666666666666019037e-02 + z * (-1.38888888888741095749e-03 + z * (2.48015872894767294178e-05 +
            z * (-2.75573143513906633035e-07 + z * (2.08757232129817482790e-09 + z * -1.13596475577881948265e-11)))));
    k &= 3;
    if (k === 0) { CSN[0] = c; CSN[1] = s; }
    else if (k === 1) { CSN[0] = -s; CSN[1] = c; }
    else if (k === 2) { CSN[0] = -c; CSN[1] = -s; }
    else { CSN[0] = s; CSN[1] = -c; }
  }

  // ================================================================= shapes
  /* Everything is one kind of thing: a few corners, anticlockwise, and a
     radius round them.  One corner is a circle, two a capsule, more a polygon. */

  /* the points round the outside, anticlockwise */
  function hull(pts) {
    var p = [], q = [], i, k, t, span = 0;
    if (pts && typeof pts[0] === 'number') { for (i = 0; i + 1 < pts.length; i += 2) if (ok(pts[i]) && ok(pts[i + 1])) p.push([pts[i], pts[i + 1]]); }
    else if (pts) for (i = 0; i < pts.length; i++) if (pts[i] && ok(pts[i][0]) && ok(pts[i][1])) p.push([pts[i][0], pts[i][1]]);
    p.sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
    for (i = 1; i < p.length; i++) span = Math.max(span, Math.abs(p[i][0] - p[0][0]), Math.abs(p[i][1] - p[0][1]));
    for (i = p.length - 1; i > 0; i--) if (Math.abs(p[i][0] - p[i - 1][0]) + Math.abs(p[i][1] - p[i - 1][1]) <= span * 1e-6) p.splice(i, 1);
    if (p.length < 3) return p;
    var tiny = span * span * 1e-7;
    function left(a, b, c) { return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > tiny; }
    function walk(from, to, by, keep) {
      for (var j = from; j !== to; j += by) {
        while (q.length >= keep && !left(q[q.length - 2], q[q.length - 1], p[j])) q.pop();
        q.push(p[j]);
      }
    }
    walk(0, p.length, 1, 2);
    t = q.length + 1;
    walk(p.length - 2, -1, -1, t);
    q.pop();
    for (k = q.length - 1; k > 0; k--) if (q[k] === q[k - 1]) q.splice(k, 1);
    return q;
  }

  /* what a description is made of: pts (flat), r, area, x and y (the middle of
     it), i (how hard it is to turn about there), for each piece */
  function round(r, out) { out.push({ pts: [0, 0], r: r, area: PI * r * r, x: 0, y: 0, i: PI * r * r * r * r / 2 }); }
  function pieces(o, out, deep) {
    var s = o.shape || (o.pts ? 'poly' : (o.shapes ? 'compound' : (o.r !== undefined && o.w === undefined ? 'circle' : 'box')));
    var w = max(0.02, Math.abs(num(o.w, 1))), h = max(0.02, Math.abs(num(o.h, num(o.w, 1)))), r, i, k, d, c;
    if (s === 'circle') round(max(0.01, Math.abs(num(o.r, w / 2))), out);
    else if (s === 'capsule') {
      r = Math.min(w, h) / 2; d = max(w, h) / 2 - r;
      if (d < 0.005) { round(r, out); return; }
      var disc = PI * r * r, bar = 4 * r * d;
      out.push({ pts: w >= h ? [-d, 0, d, 0] : [0, -d, 0, d], r: r, area: disc + bar, x: 0, y: 0,
                 i: disc * (r * r / 2 + d * d + 2 * d * (4 * r / (3 * PI))) + bar * (d * d + r * r) / 3 });
    } else if (s === 'poly') {
      var p = hull(o.pts), flat = [], A = 0, X = 0, Y = 0, I = 0;
      if (!p.length) { pieces({ shape: 'box', w: w, h: h }, out); return; }
      for (k = 0; k < 2 && p.length < 3; k++) {
        // a line or a dot: give it a little thickness, for the look of the thing
        d = [];
        for (i = 0; i < p.length; i++) d.push([p[i][0] - 0.05, p[i][1] - 0.05], [p[i][0] + 0.05, p[i][1] - 0.05], [p[i][0] + 0.05, p[i][1] + 0.05], [p[i][0] - 0.05, p[i][1] + 0.05]);
        p = hull(d);
      }
      var ox = p[0][0], oy = p[0][1];
      for (i = 0; i < p.length; i++) {
        flat.push(p[i][0], p[i][1]);
        if (i < 2) continue;
        var ax = p[i - 1][0] - ox, ay = p[i - 1][1] - oy, bx = p[i][0] - ox, by = p[i][1] - oy;
        c = ax * by - ay * bx;
        A += c / 2; X += c * (ax + bx) / 6; Y += c * (ay + by) / 6;
        I += c * (ax * ax + ax * bx + bx * bx + ay * ay + ay * by + by * by) / 12;
      }
      X /= A; Y /= A;
      out.push({ pts: flat, r: 0, area: A, x: X + ox, y: Y + oy, i: I - A * (X * X + Y * Y) });
    } else if (s === 'compound' && !(deep > 4)) {
      for (i = 0; o.shapes && i < o.shapes.length; i++) {
        var e = o.shapes[i], from = out.length, heavy;
        if (!e) continue;
        pieces(e, out, (deep || 0) + 1);
        turn(num(e.a, 0));
        var cs = CSN[0], sn = CSN[1], px = num(e.x, 0), py = num(e.y, 0);
        heavy = max(1e-3, num(e.density, 1));
        for (k = from; k < out.length; k++) {
          var one = out[k], v = one.pts;
          for (d = 0; d < v.length; d += 2) { X = v[d]; Y = v[d + 1]; v[d] = px + cs * X - sn * Y; v[d + 1] = py + sn * X + cs * Y; }
          X = one.x; Y = one.y;
          one.x = px + cs * X - sn * Y; one.y = py + sn * X + cs * Y; one.area *= heavy; one.i *= heavy;
        }
      }
      if (!out.length) pieces({ shape: 'box', w: 1, h: 1 }, out);
    } else {
      r = lim(num(o.round, 0), 0, Math.min(w, h) * 0.45);
      out.push({ pts: [r - w / 2, r - h / 2, w / 2 - r, r - h / 2, w / 2 - r, h / 2 - r, r - w / 2, h / 2 - r], r: r,
                 area: w * h, x: 0, y: 0, i: w * h * (w * w + h * h) / 12 });
    }
  }

  /* One convex piece of a body.  n counts numbers, not corners: x, y, x, y */
  function Part(body, e) {
    var n = e.pts.length;
    this.body = body; this.id = 0; this.n = n; this.r = e.r;
    this.op = new Float64Array(e.pts); this.or = e.r; this.ox = e.x; this.oy = e.y;     // as it was described
    this.lv = new Float64Array(n); this.ln = new Float64Array(n);                       // about the centre of mass
    this.v = new Float64Array(n); this.m = new Float64Array(n); this.d = new Float64Array(n >> 1);   // in the world: corners, sides' normals, how far out each side is
    this.x0 = 0.1; this.y0 = 0.1; this.x1 = 0.1; this.y1 = 0.1; this.l = 0.1; this.core = 0.1; this.arm = 0.1;
  }

  /* a part's corners and sides somewhere (into itself, or a spare) */
  function place(p, into, cx, cy, c, s) {
    var n = p.n, lv = p.lv, v = into.v, x = lv[0], y = lv[1], j;
    v[0] = cx + c * x - s * y; v[1] = cy + s * x + c * y;
    if (n === 2) return;
    var ln = p.ln, m = into.m, d = into.d;
    for (j = 2; j < n; j += 2) { x = lv[j]; y = lv[j + 1]; v[j] = cx + c * x - s * y; v[j + 1] = cy + s * x + c * y; }
    for (j = 0; j < n; j += 2) {
      x = ln[j]; y = ln[j + 1];
      var mx = c * x - s * y, my = s * x + c * y;
      m[j] = mx; m[j + 1] = my; d[j >> 1] = mx * v[j] + my * v[j + 1];
    }
  }
  function lay(b) {
    for (var i = 0; i < b.parts.length; i++) {
      var p = b.parts[i], v = p.v, n = p.n, r = p.r;
      place(p, p, b.cx, b.cy, b.c, b.s);
      var x0 = v[0], x1 = x0, y0 = v[1], y1 = y0;
      for (var j = 2; j < n; j += 2) {
        var x = v[j], y = v[j + 1];
        if (x < x0) x0 = x; else if (x > x1) x1 = x;
        if (y < y0) y0 = y; else if (y > y1) y1 = y;
      }
      p.x0 = x0 - r; p.y0 = y0 - r; p.x1 = x1 + r; p.y1 = y1 + r;
    }
  }

  /* the parts at the body's present size */
  function cut(b) {
    var k = b.size, i, j;
    b.lx = b.mx * k; b.ly = b.my * k; b.reach = 0; b.arm = 0; b.core = 1e9;
    for (i = 0; i < b.parts.length; i++) {
      var p = b.parts[i], n = p.n, lv = p.lv, mx = (p.ox - b.mx) * k, my = (p.oy - b.my) * k, core = n > 4 ? 1e9 : 0;
      p.r = p.or * k; p.arm = 0;
      for (j = 0; j < n; j += 2) {
        lv[j] = (p.op[j] - b.mx) * k; lv[j + 1] = (p.op[j + 1] - b.my) * k;
        p.arm = max(p.arm, sqrt(lv[j] * lv[j] + lv[j + 1] * lv[j + 1]));      // how far a turn swings it
      }
      b.reach = max(b.reach, p.arm + p.r); b.arm = max(b.arm, p.arm);
      for (j = 0; n > 2 && j < n; j += 2) {
        var e = j + 2 < n ? j + 2 : 0, dx = lv[e] - lv[j], dy = lv[e + 1] - lv[j + 1], l = sqrt(dx * dx + dy * dy) || 1;
        p.ln[j] = dy / l; p.ln[j + 1] = -dx / l;
        if (n > 4) core = Math.min(core, p.ln[j] * (lv[j] - mx) + p.ln[j + 1] * (lv[j + 1] - my));
      }
      p.core = core + p.r;                        // the biggest circle in it, more or less
      b.core = Math.min(b.core, p.core);
    }
    b.r = b.parts[0].n === 2 ? b.parts[0].r : 0;
  }

  // ================================================================= bodies
  function Body(w, o) {
    var bits = [], i, e, A = 0, X = 0, Y = 0, I = 0;
    // Whatever will ever hold a fraction starts out as one.  A script engine
    // lays an object out by the first values it sees; without this it changes
    // its mind, and its compiled code, over and over in the first seconds.
    this.x = this.y = this.a = this.vx = this.vy = this.w = this.cx = this.cy = this.c = this.s = this.lx = this.ly = this.mx = this.my = 0.1;
    this.px = this.py = this.pa = this.ox = this.oy = this.oa = this.x_ = this.y_ = this.a_ = this.fx = this.fy = this.ft = 0.1;
    this.still = this.size = this.r = this.reach = this.arm = this.core = 0.1;
    this.mass = this.inertia = this.im = this.ii = this.area = this.turnArea = this.density = this.friction = this.bounce = this.roll = this.belt = 0.1;
    this.linearDamp = this.angularDamp = this.gravityScale = 0.1;
    this.world = w; this.id = w.ids++;
    this.def = o; this.data = o.data === undefined ? null : o.data;
    this.kind = typeof KINDS[o.type] === 'number' ? KINDS[o.type] : DYNAMIC; this.type = NAMES[this.kind];
    this.alive = true; this.asleep = !!o.asleep && this.kind === DYNAMIC; this.active = true;
    this.x = num(o.x, 0); this.y = num(o.y, 0); this.a = num(o.a, 0);
    this.vx = num(o.vx, 0); this.vy = num(o.vy, 0); this.w = num(o.spin, 0);
    this.density = max(1e-4, num(o.density, 1));
    this.friction = max(0, num(o.friction, 0.6)); this.bounce = lim(num(o.bounce, 0.05), 0, 1); this.roll = max(0, num(o.roll, 0.01));
    this.linearDamp = max(0, num(o.linearDamp, 0)); this.angularDamp = max(0, num(o.angularDamp, 0));
    this.gravityScale = num(o.gravityScale, 1); this.belt = num(o.belt, 0);
    this.group = o.group === undefined ? 1 : o.group | 0; this.mask = o.mask === undefined ? -1 : o.mask | 0;
    this.sensor = !!o.sensor; this.bullet = !!o.bullet; this.fixedAngle = !!o.fixedAngle;
    this.parts = []; this.joints = [];
    this.size = 1; this.r = 0; this.reach = 1; this.arm = 0; this.core = 1;
    this.mass = 1; this.inertia = 1; this.im = 0; this.ii = 0;
    this.cx = 0; this.cy = 0; this.c = 1; this.s = 0; this.lx = 0; this.ly = 0;    // the centre of mass, the turn, and where the centre is in the shape
    this.x_ = this.x; this.y_ = this.y; this.a_ = this.a;   // the pose as last worked out, to notice when it is written to
    this.fx = 0; this.fy = 0; this.ft = 0;
    this.still = 0; this.isle = this.id; this.idx = 0; this.moved = 0;
    pieces(o, bits, 0);
    for (i = 0; i < bits.length; i++) { e = bits[i]; A += e.area; X += e.area * e.x; Y += e.area * e.y; }
    this.mx = X / A; this.my = Y / A;                       // the centre of mass at size 1
    for (i = 0; i < bits.length; i++) {
      e = bits[i];
      X = e.x - this.mx; Y = e.y - this.my;
      I += e.i + e.area * (X * X + Y * Y);
      this.parts.push(new Part(this, e));
      this.parts[i].id = w.partIds++;
    }
    this.shape = o.shape || (bits.length > 1 ? 'compound' : ['', 'circle', 'capsule'][bits[0].pts.length >> 1] || (o.pts ? 'poly' : 'box'));
    this.area = A; this.turnArea = max(I, 1e-9);
    if (ok(o.mass) && o.mass > 0) this.density = o.mass / A;
    cut(this);
    this.weigh_();
    this.stand_();
  }

  Body.prototype.weigh_ = function () {
    var k = this.size * this.size;
    this.mass = this.density * this.area * k;
    this.inertia = this.density * this.turnArea * k * k;
    this.im = this.kind === DYNAMIC ? 1 / this.mass : 0;
    this.ii = this.kind === DYNAMIC && !this.fixedAngle ? 1 / this.inertia : 0;
  };
  /* x, y and a are where it is: work out the rest from them */
  Body.prototype.stand_ = function () {
    turn(this.a);
    this.c = CSN[0]; this.s = CSN[1];
    this.cx = this.x + (this.c * this.lx - this.s * this.ly);
    this.cy = this.y + (this.s * this.lx + this.c * this.ly);
    this.x_ = this.x; this.y_ = this.y; this.a_ = this.a;
    this.px = this.ox = this.cx; this.py = this.oy = this.cy; this.pa = this.oa = this.a;      // where it was: a look ago, and a step ago
    lay(this);
  };
  /* has anyone written to it since? */
  Body.prototype.heed_ = function () {
    if (this.x !== this.x_ || this.y !== this.y_ || this.a !== this.a_) {
      if (!ok(this.x)) this.x = this.x_;
      if (!ok(this.y)) this.y = this.y_;
      if (!ok(this.a)) this.a = this.a_;
      this.stand_();
      this.moved = this.world.now;
      this.wake();
    }
    if (!ok(this.vx)) this.vx = 0;
    if (!ok(this.vy)) this.vy = 0;
    if (!ok(this.w)) this.w = 0;
    // one look at the sum of the rest tells whether any of them has gone bad
    if (!ok(this.friction + this.bounce + this.roll + this.belt + this.linearDamp + this.angularDamp + this.gravityScale)) {
      this.friction = num(this.friction, 0.6); this.bounce = num(this.bounce, 0); this.roll = num(this.roll, 0); this.belt = num(this.belt, 0);
      this.linearDamp = num(this.linearDamp, 0); this.angularDamp = num(this.angularDamp, 0); this.gravityScale = num(this.gravityScale, 1);
    }
    if (this.kind === STATIC) { this.vx = 0; this.vy = 0; this.w = 0; }
    else if (this.asleep && (this.vx !== 0 || this.vy !== 0 || this.w !== 0)) this.wake();
  };

  Body.prototype.wake = function () { this.still = 0; if (this.asleep) this.world.rouse_(this); return this; };
  Body.prototype.set = function (x, y, a) {
    if (ok(x)) this.x = x;
    if (ok(y)) this.y = y;
    if (ok(a)) this.a = a;
    this.heed_();
    return this;
  };
  Body.prototype.push = function (ix, iy, px, py) {
    if (this.kind !== DYNAMIC || !ok(ix) || !ok(iy)) return this;
    this.wake();
    this.vx += ix * this.im; this.vy += iy * this.im;
    if (ok(px) && ok(py)) this.w += ((px - this.cx) * iy - (py - this.cy) * ix) * this.ii;
    return this;
  };
  Body.prototype.spin = function (j) { if (this.kind === DYNAMIC && ok(j)) { this.wake(); this.w += j * this.ii; } return this; };
  Body.prototype.force = function (fx, fy, px, py) {
    if (this.kind !== DYNAMIC || !ok(fx) || !ok(fy)) return this;
    this.wake();
    this.fx += fx; this.fy += fy;
    if (ok(px) && ok(py)) this.ft += (px - this.cx) * fy - (py - this.cy) * fx;
    return this;
  };
  Body.prototype.torque = function (t) { if (this.kind === DYNAMIC && ok(t)) { this.wake(); this.ft += t; } return this; };
  Body.prototype.moveTo = function (x, y, a, dt) {
    if (this.kind === STATIC || !(dt > 0)) return this;
    this.vx = (num(x, this.x) - this.x) / dt; this.vy = (num(y, this.y) - this.y) / dt; this.w = (num(a, this.a) - this.a) / dt;
    // the speeds are the centre of mass's: allow for where that will be
    if (this.lx !== 0 || this.ly !== 0) {
      turn(num(a, this.a));
      this.vx += (CSN[0] * this.lx - CSN[1] * this.ly - this.c * this.lx + this.s * this.ly) / dt;
      this.vy += (CSN[1] * this.lx + CSN[0] * this.ly - this.s * this.lx - this.c * this.ly) / dt;
    }
    return this;
  };
  Body.prototype.setType = function (type) {
    var k = KINDS[type], w = this.world;
    if (typeof k !== 'number' || k === this.kind) return this;
    this.heed_(); this.wake();
    this.kind = k; this.type = type;
    this.weigh_();
    if (k === STATIC) { this.vx = 0; this.vy = 0; this.w = 0; }
    this.moved = w.now;
    if (this.alive) w.wakeNear_(this);
    return this;
  };
  Body.prototype.resize = function (k) {
    if (!ok(k) || k <= 0) return this;
    k = lim(k, 1e-3, 1e3);
    if (k === this.size) return this;
    this.heed_();
    this.size = k;
    cut(this);
    this.weigh_();
    var ox = this.ox, oy = this.oy, oa = this.oa;
    this.stand_();
    this.ox = ox; this.oy = oy; this.oa = oa;
    this.wake();
    if (this.kind !== DYNAMIC) { this.moved = this.world.now; this.world.wakeNear_(this); }
    return this;
  };
  Body.prototype.point = function (lx, ly, out) {
    out = list(out);
    out[0] = this.x + this.c * lx - this.s * ly; out[1] = this.y + this.s * lx + this.c * ly;
    return out;
  };
  Body.prototype.local = function (x, y, out) {
    out = list(out);
    x -= this.x; y -= this.y;
    out[0] = this.c * x + this.s * y; out[1] = this.c * y - this.s * x;
    return out;
  };
  Body.prototype.between = function (k, out) {
    out = list(out);
    k = lim(num(k, 1), 0, 1);
    if (k === 1) { out[0] = this.x; out[1] = this.y; out[2] = this.a; return out; }
    var a = this.oa + (this.a - this.oa) * k;
    turn(a);
    out[0] = this.ox + (this.cx - this.ox) * k - (CSN[0] * this.lx - CSN[1] * this.ly);
    out[1] = this.oy + (this.cy - this.oy) * k - (CSN[1] * this.lx + CSN[0] * this.ly);
    out[2] = a;
    return out;
  };
  Body.prototype.touching = function () {
    var l = this.world.contacts, out = [];
    for (var i = 0; i < l.length; i++) if (l[i].on && (l[i].a === this || l[i].b === this)) {
      var o = l[i].a === this ? l[i].b : l[i].a;
      if (out.indexOf(o) < 0) out.push(o);
    }
    return out;
  };

  // =============================================================== contacts
  /* Two parts near each other, and how they touch: the way out from a to b
     (nx, ny) and one or two points.  For each point, where it is on a and on b
     (from their centres), how far apart the surfaces are there (s, less than 0
     in an overlap), which corners made it (k), and the impulse that held it in
     the last small step, which is where the next one begins.  ``deep`` is how
     long it has been a bad overlap that would not mend. */
  function Contact() {
    this.p = null; this.q = null; this.a = null; this.b = null;
    this.seen = 0; this.done = 0; this.on = false; this.off = false; this.sensor = false;
    this.n = 0; this.k0 = 0; this.k1 = 0; this.nx = 0.1; this.ny = 0.1;
    this.ax0 = 0.1; this.ay0 = 0.1; this.bx0 = 0.1; this.by0 = 0.1; this.s0 = 0.1; this.jn0 = 0.1;
    this.ax1 = 0.1; this.ay1 = 0.1; this.bx1 = 0.1; this.by1 = 0.1; this.s1 = 0.1; this.jn1 = 0.1;
    this.jt = 0.1; this.jr = 0.1; this.deep = 0.1;
  }
  function spot(c, ax, ay, bx, by, s, key) {
    if (c.n === 0) { c.ax0 = ax; c.ay0 = ay; c.bx0 = bx; c.by0 = by; c.s0 = s; c.k0 = key; }
    else { c.ax1 = ax; c.ay1 = ay; c.bx1 = bx; c.by1 = by; c.s1 = s; c.k1 = key; }
    c.n++;
  }

  /* A dot going from (x, y) by (dx, dy) against a part swollen by r: true if it
     is met on the way, and HIT holds how far along (0..1) and the normal.  One
     that begins inside meets nothing. */
  var HIT = new Float64Array(3);
  function cast(q, x, y, dx, dy, r) {
    var v = q.v, m = q.m, d = q.d, n = q.n, best = 1, hit = false, i, t;
    r += q.r;
    for (i = 0; n > 2 && i < n; i += 2) {
      var nx = m[i], ny = m[i + 1], dn = nx * dx + ny * dy;
      if (dn >= 0) continue;
      t = (d[i >> 1] + r - nx * x - ny * y) / dn;
      if (!(t >= 0 && t <= best)) continue;
      var j = i + 2 < n ? i + 2 : 0, at = (y + dy * t - v[i + 1]) * nx - (x + dx * t - v[i]) * ny;
      if (at < -1e-7 || at > (v[j + 1] - v[i + 1]) * nx - (v[j] - v[i]) * ny + 1e-7) continue;
      best = t; hit = true; HIT[1] = nx; HIT[2] = ny;
    }
    var A = dx * dx + dy * dy;
    for (i = 0; r > 0 && A > 0 && i < n; i += 2) {
      var ex = x - v[i], ey = y - v[i + 1], B = ex * dx + ey * dy, C = ex * ex + ey * ey - r * r, D = B * B - A * C;
      if (B >= 0 || C < 0 || D <= 0) continue;
      t = (-B - sqrt(D)) / A;
      if (!(t >= 0 && t <= best)) continue;
      best = t; hit = true; HIT[1] = (ex + dx * t) / r; HIT[2] = (ey + dy * t) / r;
    }
    HIT[0] = best;
    return hit;
  }

  /* The way out of a part for a round thing at (x, y): how far its middle is
     from the corners and sides (HIT[0]) and the normal (HIT[1], HIT[2]) */
  function nearest(q, x, y) {
    var v = q.v, m = q.m, d = q.d, n = q.n, best = -1e30, at = 0, i, s, nx, ny;
    if (n === 2) {
      nx = x - v[0]; ny = y - v[1]; s = sqrt(nx * nx + ny * ny);
      if (s > 1e-9) { nx /= s; ny /= s; } else { nx = 0; ny = 1; }
      HIT[0] = s; HIT[1] = nx; HIT[2] = ny;
      return;
    }
    for (i = 0; i < n; i += 2) {
      s = m[i] * x + m[i + 1] * y - d[i >> 1];
      if (s > best) { best = s; at = i; }
    }
    nx = m[at]; ny = m[at + 1];
    if (best > 1e-9) {
      var k = at + 2 < n ? at + 2 : 0, ex = x - v[at], ey = y - v[at + 1], fx = x - v[k], fy = y - v[k + 1], tx = v[k] - v[at], ty = v[k + 1] - v[at + 1];
      if (ex * tx + ey * ty <= 0) { best = sqrt(ex * ex + ey * ey); nx = ex / best; ny = ey / best; }
      else if (fx * tx + fy * ty >= 0) { best = sqrt(fx * fx + fy * fy); nx = fx / best; ny = fy / best; }
    }
    HIT[0] = best; HIT[1] = nx; HIT[2] = ny;
  }

  /* o is round and q anything; f is 1 if o is the contact's first, else -1.
     Near enough, they touch.  If not, but they will before the step is out,
     the contact is made now, as it will be then: that is how a fast ball is
     stopped at a wall's face instead of somewhere inside it. */
  function roundAny(c, o, q, a, b, f, dt) {
    var x = o.v[0], y = o.v[1];
    nearest(q, x, y);
    var s = HIT[0], nx = HIT[1], ny = HIT[2], r = o.r + q.r, gx = x, gy = y, gap = s - r;
    if (gap > SKIN) {
      var vx = (a.vx - a.w * (y - a.cy) - b.vx + b.w * (y - b.cy)) * dt, vy = (a.vy + a.w * (x - a.cx) - b.vy - b.w * (x - b.cx)) * dt;
      if (vx * nx + vy * ny >= 0 && q.n === 2) return;
      if (!cast(q, x, y, vx, vy, o.r)) return;
      s = HIT[0]; nx = HIT[1]; ny = HIT[2];
      gx += vx * s; gy += vy * s; gap = -(vx * nx + vy * ny) * s;
      gx -= nx * o.r; gy -= ny * o.r;
    } else { gx -= nx * (s - q.r); gy -= ny * (s - q.r); }
    x -= nx * o.r; y -= ny * o.r;
    c.nx = -nx * f; c.ny = -ny * f;
    if (f > 0) spot(c, x - a.cx, y - a.cy, gx - b.cx, gy - b.cy, gap, 0);
    else spot(c, gx - b.cx, gy - b.cy, x - a.cx, y - a.cy, gap, 0);
  }

  /* The side of p that q is furthest outside of (its place in SIDE), and by
     how much (FAR); less than 0 if they overlap whichever way you look.  Hot
     functions leave their answers in slots like these: a number handed back
     would be a little piece of garbage each time. */
  var SIDE = new Int32Array(1), FAR = new Float64Array(1);
  function apart(p, q) {
    var m = p.m, d = p.d, v = q.v, n = p.n, k = q.n, best = -1e30, at = 0;
    for (var i = 0; i < n; i += 2) {
      var nx = m[i], ny = m[i + 1], low = nx * v[0] + ny * v[1];
      for (var j = 2; j < k; j += 2) { var s = nx * v[j] + ny * v[j + 1]; if (s < low) low = s; }
      low -= d[i >> 1];
      if (low > best) { best = low; at = i; }
    }
    SIDE[0] = at; FAR[0] = best;
  }

  /* the nearest points of two lines: how far along each (0..1) */
  var ALONG = new Float64Array(2);
  function lines(x1, y1, x2, y2, x3, y3, x4, y4) {
    var ux = x2 - x1, uy = y2 - y1, vx = x4 - x3, vy = y4 - y3, rx = x1 - x3, ry = y1 - y3;
    var a = ux * ux + uy * uy, e = vx * vx + vy * vy, f = vx * rx + vy * ry, c = ux * rx + uy * ry, b = ux * vx + uy * vy, den = a * e - b * b;
    var s = den > 1e-9 * a * e ? lim((b * f - c * e) / den, 0, 1) : 0, t = (b * s + f) / e;
    if (t < 0) { t = 0; s = lim(-c / a, 0, 1); } else if (t > 1) { t = 1; s = lim((b - c) / a, 0, 1); }
    ALONG[0] = s; ALONG[1] = t;
  }

  function polyPoly(c, dt) {
    var p = c.p, q = c.q, R = p.r + q.r;
    apart(p, q);
    var sp = FAR[0], ep = SIDE[0];
    apart(q, p);
    var sq = FAR[0], eq = SIDE[0];
    // measured against p's side, unless q's is plainly the better: a tie must
    // not be settled one way in this step and the other way in the next
    var flip = sq > sp + 0.0005, s = flip ? sq : sp, i1 = flip ? eq : ep;
    var P = flip ? q : p, Q = flip ? p : q, A = flip ? c.b : c.a, B = flip ? c.a : c.b;
    var v = P.v, w = Q.v, m = Q.m, n = P.n, k = Q.n, nx = P.m[i1], ny = P.m[i1 + 1], far = s - R, shift = 0, room = SKIN, i, j1 = 0, low = 1e30, f;
    // the side of the other that faces it most squarely
    for (i = 0; i < k; i += 2) { f = nx * m[i] + ny * m[i + 1]; if (f < low) { low = f; j1 = i; } }
    var i2 = i1 + 2 < n ? i1 + 2 : 0, j2 = j1 + 2 < k ? j1 + 2 : 0, x1 = v[i1], y1 = v[i1 + 1], x2 = v[i2], y2 = v[i2 + 1];
    var xa = w[j2], ya = w[j2 + 1], xb = w[j1], yb = w[j1 + 1], sgn = flip ? -1 : 1;
    if (R > 0 && (s > 1e-6 || (n === 4 && k === 4))) {
      // two rounded things: it may be end to end or corner to corner
      lines(x1, y1, x2, y2, xb, yb, xa, ya);
      var g = ALONG[0], h = ALONG[1];
      if ((g === 0 || g === 1) && (h === 0 || h === 1)) {
        var px = g ? x2 : x1, py = g ? y2 : y1, qx = h ? xa : xb, qy = h ? ya : yb, ex = qx - px, ey = qy - py, d = sqrt(ex * ex + ey * ey);
        if (d > 1e-6) {
          if (d - R > SKIN && far <= SKIN) return;     // near by the side's line, but past the end of it
          ex /= d; ey /= d;
          if (d - R <= SKIN) {
            c.nx = ex * sgn; c.ny = ey * sgn;
            px += ex * P.r; py += ey * P.r; qx -= ex * Q.r; qy -= ey * Q.r;
            i = g ? i2 : i1; j1 = h ? j2 : j1;
            if (flip) spot(c, qx - B.cx, qy - B.cy, px - A.cx, py - A.cy, d - R, (j1 << 8) + i);
            else spot(c, px - A.cx, py - A.cy, qx - B.cx, qy - B.cy, d - R, (i << 8) + j1);
            return;
          }
        }
      }
    }
    var tx = -ny, ty = nx, L = (x2 - x1) * tx + (y2 - y1) * ty, lo = (xa - x1) * tx + (ya - y1) * ty, hi = (xb - x1) * tx + (yb - y1) * ty;
    if (far > SKIN) {
      // still apart.  Will this side be met before the step is out, and will
      // there still be something in front of it by then?
      var sa = (xa - x1) * nx + (ya - y1) * ny, sb = (xb - x1) * nx + (yb - y1) * ny, ix = sa < sb ? xa : xb, iy = sa < sb ? ya : yb;
      var vx = (B.vx - B.w * (iy - B.cy) - A.vx + A.w * (iy - A.cy)) * dt, vy = (B.vy + B.w * (ix - B.cx) - A.vy - A.w * (ix - A.cx)) * dt;
      var close = -(vx * nx + vy * ny);
      if (close < far) return;
      shift = (vx * tx + vy * ty) * far / close;
      room = close + SKIN;
    }
    var from = max(0, lo + shift), to = Math.min(L, hi + shift), wide = hi - lo, graze = Math.min(GRAZE, 0.25 * L, 0.25 * wide);
    // corners that only just overlap are passing each other: without this, a
    // box sliding over a floor of tiles stubs its toe at every join
    if (to - from < graze || !(wide > 1e-9)) return;
    c.nx = nx * sgn; c.ny = ny * sgn;
    for (i = 0; i < 2; i++) {
      var u = i ? to : from;
      f = (u - shift - lo) / wide;
      var x = xa + (xb - xa) * f, y = ya + (yb - ya) * f, z = (x - x1) * nx + (y - y1) * ny - R;
      if (z > room) continue;
      ex = x1 + u * tx + nx * P.r; ey = y1 + u * ty + ny * P.r;
      x -= nx * Q.r; y -= ny * Q.r;
      if (flip) spot(c, x - B.cx, y - B.cy, ex - A.cx, ey - A.cy, z, ((i ? j1 : j2) << 8) + (i ? i2 : i1));
      else spot(c, ex - A.cx, ey - A.cy, x - B.cx, y - B.cy, z, ((i ? i2 : i1) << 8) + (i ? j1 : j2));
    }
  }

  function collide(c, dt) {
    if (c.p.n === 2) roundAny(c, c.p, c.q, c.a, c.b, 1, dt);
    else if (c.q.n === 2) roundAny(c, c.q, c.p, c.b, c.a, -1, dt);
    else polyPoly(c, dt);
  }

  // ================================================================= joints
  var PIN = 1, WELD = 2, SLIDER = 3, ROPE = 4, ROD = 5, SPRING = 6;
  var CODES = { pin: PIN, weld: WELD, slider: SLIDER, rope: ROPE, rod: ROD, spring: SPRING };

  function pt(v) { return v && ok(v[0]) && ok(v[1]) ? v : null; }
  function Joint(w, o) {
    var a = o.a instanceof Body && o.a.alive ? o.a : null, b = o.b instanceof Body && o.b.alive ? o.b : null;
    if (!a) { a = b; b = null; }
    if (a === b) b = null;
    this.world = w; this.id = w.ids++; this.def = o; this.data = o.data === undefined ? null : o.data;
    this.code = typeof CODES[o.type] === 'number' ? CODES[o.type] : PIN; this.type = this.code === PIN ? 'pin' : o.type;
    this.a = a; this.b = b; this.alive = !!a; this.broken = !a; this.on = true;
    this.collide = o.collide === undefined ? this.code >= ROPE : !!o.collide;
    this.lax = this.lay = this.lbx = this.lby = this.rest = this.length = this.freq = this.damp = this.breakForce = this.breakTorque = this.ux = this.uy = 0.1;
    var at = pt(o.at), to = pt(o.to), here = a ? [a.cx, a.cy] : [0, 0], pa, pb;
    if (this.code < ROPE) pa = pb = at || to || here;
    else if (b) { pa = at || here; pb = to || [b.cx, b.cy]; }
    else { pb = to || at || here; pa = to && at ? at : here; }
    // each end in its body's own terms, at size 1
    pa = a ? a.local(pa[0], pa[1]) : [0, 0];
    this.lax = a ? pa[0] / a.size : 0; this.lay = a ? pa[1] / a.size : 0;
    var q = b ? b.local(pb[0], pb[1]) : pb;
    this.lbx = b ? q[0] / b.size : q[0]; this.lby = b ? q[1] / b.size : q[1];
    this.rest = a ? a.a - (b ? b.a : 0) : 0;
    var e = this.ends(), d = sqrt((e[0] - e[2]) * (e[0] - e[2]) + (e[1] - e[3]) * (e[1] - e[3]));
    this.length = max(0, num(o.length, d));
    this.freq = max(0, num(o.freq, this.code === SPRING ? 3 : 0)); this.damp = max(0, num(o.damp, 0.3));
    this.motor = o.motor || null; this.limits = o.limits || null;
    this.breakForce = o.breakForce > 0 ? +o.breakForce : Infinity;
    // glue about one unit wide gives way to a twist as readily as to a pull
    this.breakTorque = o.breakTorque > 0 ? +o.breakTorque : (this.code === WELD ? this.breakForce : Infinity);
    var x = pt(o.axis) || [1, 0], l = sqrt(x[0] * x[0] + x[1] * x[1]) || 1, c = b ? b.c : 1, s = b ? b.s : 0;
    this.ux = (c * x[0] + s * x[1]) / l; this.uy = (c * x[1] - s * x[0]) / l;       // the slider's line, in b's terms
    if (l === 1 && x[0] === 0 && x[1] === 0) this.ux = 1;
    // the solver's
    this.force = 0.1; this.twist = 0.1; this.speed = 0.1; this.power = 0.1; this.was = NaN;
    this.jx = 0.1; this.jy = 0.1; this.jw = 0.1; this.jm = 0.1; this.jl = 0.1; this.ju = 0.1; this.js = 0.1;
    this.px = 0.1; this.py = 0.1; this.pw = 0.1; this.fx = 0.1; this.fy = 0.1; this.fw = 0.1;
    this.ia = 0; this.ib = 0; this.ma = 0.1; this.mb = 0.1; this.ja = 0.1; this.jb = 0.1;
    this.ax = 0.1; this.ay = 0.1; this.bx = 0.1; this.by = 0.1;          // the arms as the step began
    this.ex = 0.1; this.ey = 0.1; this.ang = 0.1;                         // the centres apart, the angle between, ditto
    this.rax = 0.1; this.ray = 0.1; this.rbx = 0.1; this.rby = 0.1; this.sa = 0.1; this.sb = 0.1; this.ta = 0.1; this.tb = 0.1;
    this.nx = 0.1; this.ny = 0.1; this.k11 = 0.1; this.k12 = 0.1; this.k22 = 0.1; this.m = 0.1; this.mw = 0.1;
    this.bias = 0.1; this.soft = 0.1; this.leak = 0.1; this.lo = 0.1; this.hi = 0.1; this.sl = 0.1; this.su = 0.1;
    this.jx = 0; this.jy = 0; this.jw = 0; this.jm = 0; this.jl = 0; this.ju = 0; this.js = 0;     // the impulses it holds with
    this.px = 0; this.py = 0; this.pw = 0; this.fx = 0; this.fy = 0; this.fw = 0; this.force = 0; this.twist = 0; this.speed = 0; this.power = 0;
  }
  Joint.prototype.ends = function (out) {
    out = list(out);
    out[0] = out[1] = 0;
    var a = this.a, b = this.b, k;
    if (a) { k = a.size; out[0] = a.x + (a.c * this.lax - a.s * this.lay) * k; out[1] = a.y + (a.s * this.lax + a.c * this.lay) * k; }
    if (b) { k = b.size; out[2] = b.x + (b.c * this.lbx - b.s * this.lby) * k; out[3] = b.y + (b.s * this.lbx + b.c * this.lby) * k; }
    else { out[2] = this.lbx; out[3] = this.lby; }
    return out;
  };
  /* how far round (pin) or along (slider) it is from where it was made */
  Joint.prototype.travel = function () {
    if (!this.a) return 0;
    if (this.code !== SLIDER) return this.a.a - (this.b ? this.b.a : 0) - this.rest;
    var e = this.ends(), c = this.b ? this.b.c : 1, s = this.b ? this.b.s : 0;
    return (e[0] - e[2]) * (c * this.ux - s * this.uy) + (e[1] - e[3]) * (s * this.ux + c * this.uy);
  };

  /* Once a look: who is who, and where */
  Joint.prototype.ready_ = function (w, ratio) {
    var a = this.a, b = this.b, x, y;
    this.ia = a.idx; this.ib = b ? b.idx : 0;
    this.ma = w.IM[this.ia]; this.ja = w.II[this.ia]; this.mb = w.IM[this.ib]; this.jb = w.II[this.ib];
    x = this.lax * a.size - a.lx; y = this.lay * a.size - a.ly;
    this.ax = a.c * x - a.s * y; this.ay = a.s * x + a.c * y;
    if (b) { x = this.lbx * b.size - b.lx; y = this.lby * b.size - b.ly; this.bx = b.c * x - b.s * y; this.by = b.s * x + b.c * y; this.ex = a.cx - b.cx; this.ey = a.cy - b.cy; }
    else { this.bx = 0; this.by = 0; this.ex = a.cx - this.lbx; this.ey = a.cy - this.lby; }
    this.ang = a.a - (b ? b.a : 0) - this.rest;
    this.jx *= ratio; this.jy *= ratio; this.jw *= ratio; this.jm *= ratio; this.jl *= ratio; this.ju *= ratio; this.js *= ratio;
    var m = this.motor, l = this.limits;
    this.speed = m ? num(m.speed, 0) : 0; this.power = m ? max(0, num(m.torque, num(m.force, 0))) : 0;
    this.lo = l ? num(l[0], -Infinity) : -Infinity; this.hi = l ? num(l[1], Infinity) : Infinity;
    if (this.lo > this.hi) { x = this.lo; this.lo = this.hi; this.hi = x; }
  };
  /* where the arms have got to since then */
  Joint.prototype.arms_ = function (w) {
    var c = w.DC[this.ia], s = w.DS[this.ia];
    this.rax = this.ax + c * this.ax - s * this.ay; this.ray = this.ay + s * this.ax + c * this.ay;
    c = w.DC[this.ib]; s = w.DS[this.ib];
    this.rbx = this.bx + c * this.bx - s * this.by; this.rby = this.by + s * this.bx + c * this.by;
  };
  /* two lines of force through the arms: the matrix that turns a slip into the
     impulse that stops it (kept already turned over) */
  Joint.prototype.grip_ = function () {
    var ja = this.ja, jb = this.jb, x = this.rax, y = this.ray, u = this.rbx, v = this.rby, m = this.ma + this.mb;
    var a = m + ja * y * y + jb * v * v, b = -ja * x * y - jb * u * v, d = m + ja * x * x + jb * u * u, det = a * d - b * b;
    det = det > 0 ? 1 / det : 0;
    this.k11 = d * det; this.k12 = -b * det; this.k22 = a * det;
  };

  /* Each small step begins with the last one's answer */
  Joint.prototype.start_ = function (w) {
    var ia = this.ia, ib = this.ib, VX = w.VX, VY = w.VY, VW = w.VW, code = this.code, h = w.h, inv = 1 / h;
    this.arms_(w);
    var dx = this.ex + w.DX[ia] - w.DX[ib] + this.rax - this.rbx, dy = this.ey + w.DY[ia] - w.DY[ib] + this.ray - this.rby;
    var ang = this.ang + w.DA[ia] - w.DA[ib], px = 0, py = 0, la = 0, lb = 0, k, C = 0, om;
    this.mw = this.ja + this.jb > 0 ? 1 / (this.ja + this.jb) : 0;
    if (code < SLIDER) {
      this.grip_();
      px = this.jx; py = this.jy;
      k = this.jw + this.jm + this.jl - this.ju + this.js;
      la = this.rax * py - this.ray * px + k; lb = this.rbx * py - this.rby * px + k;
      this.m = this.mw; C = ang;
    } else {
      if (code === SLIDER) {
        var b = this.b, c = b ? b.c : 1, s = b ? b.s : 0, x = c * this.ux - s * this.uy, y = s * this.ux + c * this.uy;
        c = w.DC[ib]; s = w.DS[ib];
        this.nx = x + c * x - s * y; this.ny = y + s * x + c * y;
        C = dx * this.nx + dy * this.ny;
      } else {
        var len = sqrt(dx * dx + dy * dy);
        if (len > 1e-6) { this.nx = dx / len; this.ny = dy / len; } else { this.nx = 0; this.ny = 1; }
        C = len - this.length;
        dx = 0; dy = 0;
      }
      // the arms of a push along the line, and (slider) of one across it
      var nx = this.nx, ny = this.ny, ox = this.rbx + dx, oy = this.rby + dy;
      this.sa = this.rax * ny - this.ray * nx; this.sb = ox * ny - oy * nx;
      this.ta = this.rax * nx + this.ray * ny; this.tb = ox * nx + oy * ny;
      k = this.ma + this.mb + this.ja * this.sa * this.sa + this.jb * this.sb * this.sb;
      this.m = k > 0 ? 1 / k : 0;
      k = this.jm + this.jl - this.ju + this.js + this.jx;
      if (code === SLIDER) {
        k -= this.jx;
        px = k * nx - this.jx * ny; py = k * ny + this.jx * nx;
        la = k * this.sa + this.jx * this.ta + this.jw; lb = k * this.sb + this.jx * this.tb + this.jw;
        var m = this.ma + this.mb, a = m + this.ja * this.ta * this.ta + this.jb * this.tb * this.tb, e = this.ja * this.ta + this.jb * this.tb, d = this.ja + this.jb;
        if (d === 0) d = 1;
        k = a * d - e * e; k = k > 0 ? 1 / k : 0;
        this.k11 = d * k; this.k12 = -e * k; this.k22 = a * k;
      } else { px = k * nx; py = k * ny; la = k * this.sa; lb = k * this.sb; }
    }
    // a spring: how much of the way back to rest this small step should go
    if (this.freq > 0) {
      om = 2 * PI * this.freq; k = 2 * this.damp + h * om;
      var a2 = h * om * k, a3 = 1 / (1 + a2);
      this.bias = om / k * C; this.soft = a2 * a3; this.leak = a3;
    }
    // room left before a limit, or the end of the rope, as a speed
    if (code === ROPE) this.su = C < 0 && (C < -SLACK || this.jx === 0) ? C * inv : 0;
    else if (this.limits) {
      k = C - this.lo; this.sl = k > 0 && (k > SLACK || this.jl === 0) ? k * inv : 0;
      k = this.hi - C; this.su = k > 0 && (k > SLACK || this.ju === 0) ? k * inv : 0;
    }
    VX[ia] += this.ma * px; VY[ia] += this.ma * py; VW[ia] += this.ja * la;
    VX[ib] -= this.mb * px; VY[ib] -= this.mb * py; VW[ib] -= this.jb * lb;
  };

  /* One go at stopping what the joint forbids */
  Joint.prototype.hold_ = function (w) {
    var ia = this.ia, ib = this.ib, VX = w.VX, VY = w.VY, VW = w.VW, ma = this.ma, mb = this.mb, ja = this.ja, jb = this.jb, code = this.code;
    var ux = VX[ia], uy = VY[ia], wa = VW[ia], vx = VX[ib], vy = VY[ib], wb = VW[ib], was, c, d, e, j = 0, k;
    // the way it is free to go: springs, motors, limits, the end of the rope
    var spin = code < SLIDER, nx = spin ? 0 : this.nx, ny = spin ? 0 : this.ny, sa = spin ? 1 : this.sa, sb = spin ? 1 : this.sb, m = this.m;
    c = (ux - vx) * nx + (uy - vy) * ny + wa * sa - wb * sb;
    if (code === ROD) { j = -m * c; this.jx += j; }
    else if (code === ROPE) { was = this.jx; d = was - m * (c + this.su); if (d > 0) d = 0; this.jx = d; j = d - was; }
    else if (code === WELD) {
      j = this.freq > 0 ? -m * this.soft * (c + this.bias) - this.leak * this.jw : -m * c;
      this.jw += j;
    } else {
      k = m > 0 ? 1 / m : 0;
      if (this.freq > 0) { d = -m * this.soft * (c + this.bias) - this.leak * this.js; this.js += d; j += d; c += k * d; }
      if (this.power > 0) { was = this.jm; d = this.power * w.h; d = lim(was - m * (c - this.speed), -d, d); this.jm = d; d -= was; j += d; c += k * d; }
      else this.jm = 0;
      if (this.limits) {
        was = this.jl; d = was - m * (c + this.sl); if (d < 0) d = 0; this.jl = d; d -= was; j += d; c += k * d;
        was = this.ju; d = was - m * (this.su - c); if (d < 0) d = 0; this.ju = d; d -= was; j -= d;
      } else { this.jl = 0; this.ju = 0; }
    }
    ux += ma * j * nx; uy += ma * j * ny; wa += ja * j * sa;
    vx -= mb * j * nx; vy -= mb * j * ny; wb -= jb * j * sb;
    if (spin) {
      // the two points stay one point
      c = ux - wa * this.ray - vx + wb * this.rby; d = uy + wa * this.rax - vy - wb * this.rbx;
      e = -(this.k11 * c + this.k12 * d); k = -(this.k12 * c + this.k22 * d);
      this.jx += e; this.jy += k;
      ux += ma * e; uy += ma * k; wa += ja * (this.rax * k - this.ray * e);
      vx -= mb * e; vy -= mb * k; wb -= jb * (this.rbx * k - this.rby * e);
    } else if (code === SLIDER) {
      // it stays on its line, and square to it
      c = (uy - vy) * nx - (ux - vx) * ny + wa * this.ta - wb * this.tb; d = wa - wb;
      e = -(this.k11 * c + this.k12 * d); k = -(this.k12 * c + this.k22 * d);
      this.jx += e; this.jw += k;
      ux -= ma * e * ny; uy += ma * e * nx; wa += ja * (e * this.ta + k);
      vx += mb * e * ny; vy -= mb * e * nx; wb -= jb * (e * this.tb + k);
    }
    if (ma > 0 || ja > 0) { VX[ia] = ux; VY[ia] = uy; VW[ia] = wa; }
    if (mb > 0 || jb > 0) { VX[ib] = vx; VY[ib] = vy; VW[ib] = wb; }
  };
  /* what it carried in this small step, for breaking */
  Joint.prototype.count_ = function () {
    var k;
    if (this.code < SLIDER) { this.px += this.jx; this.py += this.jy; this.pw += this.jw + this.jm + this.jl - this.ju + this.js; }
    else if (this.code === SLIDER) {
      k = this.jm + this.jl - this.ju + this.js;
      this.px += k * this.nx - this.jx * this.ny; this.py += k * this.ny + this.jx * this.nx; this.pw += this.jw;
    } else { k = this.jx + this.js; this.px += k * this.nx; this.py += k * this.ny; }
  };

  /* Put right where it has got to, without giving it any speed: by a unit at
     the most each time, for when someone has carried one end off */
  Joint.prototype.mend_ = function (w) {
    var ia = this.ia, ib = this.ib, DX = w.DX, DY = w.DY, DA = w.DA, ma = this.ma, mb = this.mb, ja = this.ja, jb = this.jb, code = this.code, e, k, C, x, y;
    if (code === SPRING) return;
    this.arms_(w);
    var dx = this.ex + DX[ia] - DX[ib] + this.rax - this.rbx, dy = this.ey + DY[ia] - DY[ib] + this.ray - this.rby, ang = this.ang + DA[ia] - DA[ib];
    if (code < SLIDER) {
      // the angle first, then the point
      C = code === WELD ? (this.freq > 0 ? 0 : ang) : (ang < this.lo ? ang - this.lo : (ang > this.hi ? ang - this.hi : 0));
      if (C !== 0 && this.mw > 0) {
        k = -lim(C, -0.2, 0.2) * this.mw;
        w.nudge_(ia, 0, 0, ja * k); w.nudge_(ib, 0, 0, -jb * k);
        this.arms_(w);
        dx = this.ex + DX[ia] - DX[ib] + this.rax - this.rbx; dy = this.ey + DY[ia] - DY[ib] + this.ray - this.rby;
      }
      this.grip_();
      C = sqrt(dx * dx + dy * dy);
      if (C > 1) { dx /= C; dy /= C; }
      e = -(this.k11 * dx + this.k12 * dy); k = -(this.k12 * dx + this.k22 * dy);
      w.nudge_(ia, ma * e, ma * k, ja * (this.rax * k - this.ray * e));
      w.nudge_(ib, -mb * e, -mb * k, -jb * (this.rbx * k - this.rby * e));
    } else if (code === SLIDER) {
      var b = this.b, c = b ? b.c : 1, s = b ? b.s : 0;
      x = c * this.ux - s * this.uy; y = s * this.ux + c * this.uy; c = w.DC[ib]; s = w.DS[ib];
      var nx = x + c * x - s * y, ny = y + s * x + c * y, ox = this.rbx + dx, oy = this.rby + dy;
      var ta = this.rax * nx + this.ray * ny, tb = ox * nx + oy * ny, off = lim(dy * nx - dx * ny, -1, 1), along = dx * nx + dy * ny;
      var a = ma + mb + ja * ta * ta + jb * tb * tb, f = ja * ta + jb * tb, d = ja + jb || 1, det = a * d - f * f;
      det = det > 0 ? 1 / det : 0;
      e = -(d * off - f * ang) * det; k = -(a * ang - f * off) * det;
      w.nudge_(ia, -ma * e * ny, ma * e * nx, ja * (e * ta + k)); w.nudge_(ib, mb * e * ny, -mb * e * nx, -jb * (e * tb + k));
      C = along < this.lo ? along - this.lo : (along > this.hi ? along - this.hi : 0);
      if (C !== 0) { k = -lim(C, -1, 1) / (ma + mb); w.nudge_(ia, ma * k * nx, ma * k * ny, 0); w.nudge_(ib, -mb * k * nx, -mb * k * ny, 0); }
    } else {
      var len = sqrt(dx * dx + dy * dy);
      C = len - this.length;
      if (len < 1e-6 || (code === ROPE && C <= 0)) return;
      x = dx / len; y = dy / len;
      var sa = this.rax * y - this.ray * x, sb = this.rbx * y - this.rby * x;
      k = ma + mb + ja * sa * sa + jb * sb * sb;
      k = k > 0 ? -lim(C, -1, 1) / k : 0;
      w.nudge_(ia, ma * k * x, ma * k * y, ja * k * sa); w.nudge_(ib, -mb * k * x, -mb * k * y, -jb * k * sb);
    }
  };

  // ============================================================== the world
  function Phys2D(o) {
    o = o || {};
    var g = o.gravity || [0, -30];
    this.gravity = [num(g[0], 0), num(g[1], -30)];
    this.iterations = num(o.iterations, 10);         // small steps in a sixtieth of a second
    this.posIterations = num(o.posIterations, 3);    // goes at taking overlaps out, each step
    this.sleeping = o.sleeping !== false;
    this.field = typeof o.field === 'function' ? o.field : null;
    this.filter = typeof o.filter === 'function' ? o.filter : null;
    this.hitMin = num(o.hitMin, 1);
    this.maxSpeed = num(o.maxSpeed, 400); this.maxSpin = num(o.maxSpin, 200);
    this.bodies = []; this.joints = []; this.contacts = [];
    this.stats = { bodies: 0, awake: 0, pairs: 0, contacts: 0, joints: 0, deepest: 0, fastest: 0 };
    this.fns = { begin: [], end: [], hit: [], 'break': [] };
    this.ids = 1; this.partIds = 1; this.now = 1; this.epoch = 0;
    this.busy = false; this.ops = []; this.told = []; this.tells = 0;
    this.gx = this.gravity[0]; this.gy = this.gravity[1]; this.h = 0.1; this.wrong = 0.1; this.span = 0.1; this.left = 0; this.hWas = 0.1; this.hWas = 0;
    this.ord = []; this.mess = false;                // the parts from left to right
    this.pool = []; this.table = new Int32Array(1024); this.stale = false;
    this.live = [null]; this.held = []; this.nb = 0; this.nc = 0; this.nj = 0;
    this.capB = 0; this.capC = 0; this.capP = 0;
    this.roomB_(256); this.roomC_(512); this.roomP_(256);
  }

  /* the solver's own tables.  They only ever grow. */
  function more(old, n) { var a = new Float64Array(n); if (old) a.set(old); return a; }
  var BODY = ['VX', 'VY', 'VW', 'IM', 'II', 'DX', 'DY', 'DA', 'DC', 'DS', 'AX', 'AY', 'AW', 'LD', 'AD', 'ST'];
  Phys2D.prototype.roomB_ = function (n) {
    if (n <= this.capB) return;
    n = this.capB = max(n, this.capB * 2);
    for (var i = 0; i < BODY.length; i++) this[BODY[i]] = more(this[BODY[i]], n);
    this.UF = new Int32Array(n);
  };
  Phys2D.prototype.roomC_ = function (n) {
    if (n <= this.capC) return;
    n = this.capC = max(n, this.capC * 2);
    this.CF = more(this.CF, n * CS); this.CI = new Int32Array(n * 4);
  };
  Phys2D.prototype.roomP_ = function (n) {
    if (n <= this.capP) return;
    n = this.capP = max(n, this.capP * 2);
    this.X0 = new Float64Array(n); this.X1 = new Float64Array(n); this.Y0 = new Float64Array(n); this.Y1 = new Float64Array(n); this.FL = new Uint8Array(n);
  };

  // ------------------------------------------------------- coming and going
  /* While handlers are being told things (busy), these wait their turn */
  Phys2D.prototype.add = function (o) {
    var b = new Body(this, o || {});
    if (this.busy) this.ops.push({ op: 'add', it: b }); else this.insert_(b);
    return b;
  };
  Phys2D.prototype.insert_ = function (b) {
    if (!b.alive) return;
    this.bodies.push(b);
    for (var i = 0; i < b.parts.length; i++) this.ord.push(b.parts[i]);
    if (b.parts.length + this.bodies.length > 8) this.mess = true;
    if (b.kind !== DYNAMIC) this.wakeNear_(b);
  };
  Phys2D.prototype.joint = function (o) {
    var j = new Joint(this, o || {});
    if (!j.alive) return j;
    if (this.busy) this.ops.push({ op: 'join', it: j }); else this.join_(j);
    return j;
  };
  Phys2D.prototype.join_ = function (j) {
    if (!j.alive || !j.a.alive || (j.b && !j.b.alive)) { j.alive = false; return; }
    this.joints.push(j); j.a.joints.push(j); j.a.wake();
    if (j.b) { j.b.joints.push(j); j.b.wake(); }
  };
  Phys2D.prototype.remove = function (it) {
    if (!it || !it.alive || it.world !== this) return this;
    it.alive = false;
    if (this.busy) this.ops.push({ op: 'drop', it: it }); else { this.drop_(it); this.tell_(); }
    return this;
  };
  Phys2D.prototype.drop_ = function (it) {
    var i, c, l = this.contacts, k = 0;
    if (it instanceof Joint) {
      unlist(this.joints, it); unlist(it.a.joints, it); it.a.wake();
      if (it.b) { unlist(it.b.joints, it); it.b.wake(); }
      return;
    }
    for (i = 0; i < l.length; i++) {
      c = l[i];
      if (c.a !== it && c.b !== it) { l[k++] = c; continue; }
      if (c.on) this.part_(c);
      this.scrap_(c);
    }
    if (k !== l.length) { l.length = k; this.stale = true; }
    while (it.joints.length) { it.joints[0].alive = false; this.drop_(it.joints[0]); }
    for (i = 0, k = 0; i < this.ord.length; i++) if (this.ord[i].body !== it) this.ord[k++] = this.ord[i];
    this.ord.length = k;
    unlist(this.bodies, it);
  };
  function unlist(l, it) { var i = l.indexOf(it); if (i >= 0) l.splice(i, 1); }
  Phys2D.prototype.scrap_ = function (c) { c.p = c.q = c.a = c.b = null; c.on = c.off = false; c.n = 0; this.pool.push(c); };
  Phys2D.prototype.clear = function () {
    if (this.busy) { this.ops.push({ op: 'clear', it: null }); return this; }
    var i;
    for (i = 0; i < this.bodies.length; i++) { this.bodies[i].alive = false; this.bodies[i].joints.length = 0; }
    for (i = 0; i < this.joints.length; i++) this.joints[i].alive = false;
    for (i = 0; i < this.contacts.length; i++) this.scrap_(this.contacts[i]);
    this.bodies.length = this.joints.length = this.contacts.length = this.ord.length = 0;
    this.ids = this.partIds = this.now = 1; this.stale = true; this.hWas = 0; this.epoch++;       // as good as new
    return this;
  };

  /* a sleeping body wakes with the whole heap it went to sleep in */
  Phys2D.prototype.rouse_ = function (b) {
    var l = this.bodies, isle = b.isle, i, o;
    for (i = 0; i < l.length; i++) { o = l[i]; if (o.asleep && o.isle === isle) { o.asleep = false; o.still = 0; o.active = true; } }
    b.asleep = false; b.still = 0; b.active = true;
  };
  Phys2D.prototype.wakeAll = function () { for (var i = 0; i < this.bodies.length; i++) this.bodies[i].wake(); return this; };
  /* something that does not move by itself has come, gone or changed here */
  Phys2D.prototype.wakeNear_ = function (b) {
    for (var i = 0; i < this.bodies.length; i++) {
      var o = this.bodies[i];
      for (var j = 0; o !== b && o.asleep && j < b.parts.length; j++) for (var k = 0; k < o.parts.length; k++) {
        var p = b.parts[j], q = o.parts[k];
        if (p.x0 < q.x1 + 0.05 && q.x0 < p.x1 + 0.05 && p.y0 < q.y1 + 0.05 && q.y0 < p.y1 + 0.05) { o.wake(); break; }
      }
    }
  };

  // ----------------------------------------------------------------- events
  Phys2D.prototype.on = function (name, fn) {
    var self = this;
    if (!Array.isArray(this.fns[name]) || typeof fn !== 'function') return function () {};
    this.fns[name] = this.fns[name].concat([fn]);
    return function () { self.off(name, fn); };
  };
  Phys2D.prototype.off = function (name, fn) {
    if (Array.isArray(this.fns[name])) this.fns[name] = fn ? this.fns[name].filter(function (f) { return f !== fn; }) : [];
    return this;
  };
  /* Write an event down, to be told when it is safe to.  The slips are used
     over and over. */
  Phys2D.prototype.note_ = function (kind, a, b) {
    if (!this.fns[kind].length) return null;
    var e = this.told[this.tells];
    if (!e) e = this.told[this.tells] = { kind: '', a: null, b: null, c: null, impulse: 0.1, speed: 0.1, x: 0.1, y: 0.1, nx: 0.1, ny: 0.1, force: 0.1 };
    this.tells++;
    e.kind = kind; e.a = a; e.b = b; e.c = null; e.impulse = 0; e.speed = 0; e.force = 0;
    return e;
  };
  Phys2D.prototype.where_ = function (e, c) {
    if (!e) return e;
    e.c = c; e.nx = c.nx; e.ny = c.ny;
    // between the two points, or at whichever is really touching
    var k = c.n < 2 || c.s1 > c.s0 + SKIN ? 0 : (c.s0 > c.s1 + SKIN ? 1 : 0.5);
    e.x = c.b.cx + c.bx0 * (1 - k) + (k ? c.bx1 * k : 0); e.y = c.b.cy + c.by0 * (1 - k) + (k ? c.by1 * k : 0);
    return e;
  };
  /* a body made of several parts begins and ends once, not once for each */
  Phys2D.prototype.other_ = function (c) {
    if (c.a.parts.length + c.b.parts.length < 3) return false;
    for (var i = 0, l = this.contacts; i < l.length; i++) if (l[i] !== c && l[i].on && l[i].a === c.a && l[i].b === c.b) return true;
    return false;
  };
  Phys2D.prototype.part_ = function (c) {
    c.on = false;
    if (!this.other_(c)) this.where_(this.note_('end', c.a, c.b), c);
    if (!c.sensor) { c.a.wake(); c.b.wake(); }
  };
  Phys2D.prototype.tell_ = function () {
    if (this.busy) return;
    for (var rounds = 0; (this.tells || this.ops.length) && rounds < 100; rounds++) {
      this.busy = true;
      try {
        for (var i = 0; i < this.tells; i++) {
          var e = this.told[i], l = this.fns[e.kind], j;
          if (e.kind === 'break') { for (j = 0; j < l.length; j++) l[j](e.a, e); continue; }
          if (e.kind !== 'end' && !(e.a.alive && e.b.alive)) continue;     // one of them was removed a moment ago
          for (j = 0; j < l.length; j++) if (l[j](e.a, e.b, e) === false && e.kind === 'begin') this.pass_(e.a, e.b);
        }
      } finally { this.tells = 0; this.busy = false; }
      var ops = this.ops;
      this.ops = [];
      for (i = 0; i < ops.length; i++) {
        var op = ops[i].op, it = ops[i].it;
        if (op === 'add') this.insert_(it);
        else if (op === 'join') this.join_(it);
        else if (op === 'drop') this.drop_(it);
        else if (op === 'clear') this.clear();
        else if (op === 'load') this.load(it);
      }
    }
  };
  Phys2D.prototype.pass_ = function (a, b) {
    for (var i = 0, l = this.contacts; i < l.length; i++) if (l[i].a === a && l[i].b === b) l[i].off = true;
  };

  // ------------------------------------------------------------ who is near
  /* The parts are kept in order from left to right; each is compared with the
     ones that begin before it ends.  Ties go by age, so the order does not
     depend on what happened before a load(). */
  function leftmost(a, b) { return a.l - b.l || a.id - b.id; }
  Phys2D.prototype.sweep_ = function (dt) {
    var ord = this.ord, n = ord.length, now = this.now, i, j, p, b, l, e, f, pairs = 0;
    this.roomP_(n);
    for (i = 0; i < n; i++) { p = ord[i]; b = p.body; e = b.vx * dt; p.l = p.x0 - SKIN - (e < 0 ? -e : 0) - Math.abs(b.w) * dt * p.arm; }
    if (this.mess) { ord.sort(leftmost); this.mess = false; }
    else for (i = 1; i < n; i++) {
      p = ord[i]; l = p.l; e = p.id;
      for (j = i - 1; j >= 0 && (ord[j].l > l || (ord[j].l === l && ord[j].id > e)); j--) ord[j + 1] = ord[j];
      ord[j + 1] = p;
    }
    var X0 = this.X0, X1 = this.X1, Y0 = this.Y0, Y1 = this.Y1, FL = this.FL;
    for (i = 0; i < n; i++) {
      // the box round it, stretched to where it may get to in this step
      p = ord[i]; b = p.body; f = SKIN + Math.abs(b.w) * dt * p.arm;
      e = b.vx * dt; X0[i] = p.l; X1[i] = p.x1 + f + (e > 0 ? e : 0);
      e = b.vy * dt; Y0[i] = p.y0 - f + (e < 0 ? e : 0); Y1[i] = p.y1 + f + (e > 0 ? e : 0);
      FL[i] = b.active ? 1 : 0;
    }
    this.index_();
    for (i = 0; i < n; i++) {
      var hx = X1[i], ly = Y0[i], hy = Y1[i];
      f = FL[i];
      for (j = i + 1; j < n && X0[j] <= hx; j++) {
        if ((f | FL[j]) === 0 || Y0[j] > hy || Y1[j] < ly) continue;
        pairs++;
        this.pair_(ord[i], ord[j], now);
      }
    }
    this.stats.pairs = pairs;
  };

  /* contacts by their two parts */
  function slot(p, q, m) { var h = Math.imul(p.id, 0x9E3779B1) ^ Math.imul(q.id, 0x85EBCA6B); return (h ^ (h >>> 15)) & m; }
  Phys2D.prototype.index_ = function () {
    var l = this.contacts, t = this.table;
    while (l.length * 3 > t.length) { t = this.table = new Int32Array(t.length * 2); this.stale = true; }
    if (!this.stale) return;
    t.fill(0);
    for (var i = 0, m = t.length - 1; i < l.length; i++) { var h = slot(l[i].p, l[i].q, m); while (t[h]) h = (h + 1) & m; t[h] = i + 1; }
    this.stale = false;
  };
  Phys2D.prototype.pair_ = function (p, q, now) {
    var a = p.body, b = q.body, t, i, c, k, h, l = this.contacts, T = this.table, m = T.length - 1;
    if (a === b) return;
    if (p.id > q.id) { t = p; p = q; q = t; t = a; a = b; b = t; }
    if (!(a.mask & b.group) || !(b.mask & a.group)) return;
    if (a.sensor || b.sensor) { if ((a.sensor && b.sensor) || (a.kind === STATIC && b.kind === STATIC)) return; }
    else if (a.kind !== DYNAMIC && b.kind !== DYNAMIC) return;
    if (a.joints.length && b.joints.length) for (i = 0; i < a.joints.length; i++) { t = a.joints[i]; if (t.on && !t.collide && (t.a === b || t.b === b)) return; }
    for (h = slot(p, q, m), k = T[h]; k; h = (h + 1) & m, k = T[h]) { c = l[k - 1]; if (c.p === p && c.q === q) { c.seen = now; return; } }
    if (this.filter && this.filter(a, b) === false) return;
    c = this.pool.length ? this.pool.pop() : new Contact();
    // nothing of who had it before may be left in it, used or not: that is how
    // two runs of the same thing come to differ
    for (i = 0; i < KEEPC.length; i++) c[KEEPC[i]] = 0;
    c.p = p; c.q = q; c.a = a; c.b = b; c.seen = now; c.done = 0; c.on = false; c.off = false; c.sensor = false;
    l.push(c);
    T[h] = l.length;
    if (l.length * 3 > T.length) this.index_();
  };

  /* Let go of pairs that are no longer near, and see how the rest touch */
  Phys2D.prototype.meet_ = function (dt) {
    var l = this.contacts, now = this.now, n = l.length, i, k = 0, c, woke;
    for (i = 0; i < n; i++) {
      c = l[i];
      if (c.seen === now || !(c.a.active || c.b.active)) { l[k++] = c; continue; }
      if (c.on) this.part_(c);
      this.scrap_(c);
    }
    if (k !== n) { l.length = k; this.stale = true; }
    do {
      woke = false;
      for (i = 0; i < l.length; i++) {
        c = l[i];
        if (c.done === now || !(c.a.active || c.b.active)) continue;
        c.done = now;
        this.touch_(c, dt);
        if (c.n && !c.sensor && !c.off) {
          if (c.a.asleep) { c.a.wake(); woke = true; }
          if (c.b.asleep) { c.b.wake(); woke = true; }
        }
      }
    } while (woke);
  };
  Phys2D.prototype.touch_ = function (c, dt) {
    var was = c.n, k0 = c.k0, k1 = c.k1, j0 = c.jn0, j1 = c.jn1;
    c.n = 0; c.jn0 = 0; c.jn1 = 0;
    c.sensor = c.a.sensor || c.b.sensor;
    collide(c, dt);
    if (c.n) {
      // the same corners as last time carry on where they left off
      if (was) {
        if (c.k0 === k0) c.jn0 = j0; else if (was > 1 && c.k0 === k1) c.jn0 = j1;
        if (c.n > 1) { if (c.k1 === k0) c.jn1 = j0; else if (was > 1 && c.k1 === k1) c.jn1 = j1; }
      }
      if (!c.on) {
        c.on = true;
        var e = this.other_(c) ? null : this.where_(this.note_('begin', c.a, c.b), c);
        if (e) {
          var a = c.a, b = c.b, x = e.x, y = e.y, na = (x - a.cx) * c.ny - (y - a.cy) * c.nx, nb = (x - b.cx) * c.ny - (y - b.cy) * c.nx;
          e.speed = max(0, (a.vx - b.vx) * c.nx + (a.vy - b.vy) * c.ny + a.w * na - b.w * nb);
          k0 = a.im + b.im + a.ii * na * na + b.ii * nb * nb;
          e.impulse = k0 > 0 ? e.speed / k0 : 0;
        }
      }
    } else {
      c.jt = 0; c.jr = 0;
      if (c.on) { c.off = false; this.part_(c); }
    }
  };

  // ================================================================= a step
  /* A step is so many small ones, and every few of those (a "look") the world
     is searched afresh for what touches what.  When all is slow one look does
     for the whole step; the faster things go the more often it looks, so that
     a block that has just been hit meets the next one where it stands, and
     not half way through it. */
  Phys2D.prototype.step = function (dt) {
    dt = +dt;
    if (!(dt > 0) || this.busy) return this;
    if (dt > 0.5) dt = 0.5;                          // after a long pause: carry on, do not catch up
    var left = lim(Math.round(dt * 60 * num(this.iterations, 10)), 1, 600), h = dt / left, epoch = this.epoch, l = this.bodies, i, n;
    this.heed_();
    for (i = 0; i < l.length; i++) { l[i].ox = l[i].cx; l[i].oy = l[i].cy; l[i].oa = l[i].a; }
    for (i = 0; i < this.joints.length; i++) { n = this.joints[i]; n.px = 0; n.py = 0; n.pw = 0; }
    this.span = dt;
    while (left > 0 && this.epoch === epoch) {
      n = this.pace_(h);
      if (n > left - 2) n = left;
      left -= n; this.left = left;
      this.look_(n, h);
      if (left > 0) this.heed_();
    }
    for (i = 0, l = this.bodies; i < l.length; i++) { l[i].fx = 0; l[i].fy = 0; l[i].ft = 0; }
    return this;
  };
  /* how many small steps until the fastest thing has gone half its own size */
  Phys2D.prototype.pace_ = function (h) {
    var l = this.bodies, n = max(1, floor(LONG / h)), i, b, v;
    for (i = 0; i < l.length; i++) {
      b = l[i];
      if (!b.active || b.kind === STATIC) continue;
      v = (sqrt(b.vx * b.vx + b.vy * b.vy) + Math.abs(b.w) * b.arm * 0.5) * h;
      if (v * n > max(0.12, b.core * 0.5)) n = max(2, floor(max(0.12, b.core * 0.5) / v));
    }
    return n;
  };

  Phys2D.prototype.look_ = function (n, h) {
    var epoch = this.epoch, dt = n * h;
    this.now++;
    this.sweep_(dt);
    this.meet_(dt);
    if (this.tells) {
      this.tell_();
      if (this.epoch !== epoch) return;              // a handler went back in time: this step never was
      this.heed_();
    }
    this.solve_(n, h);
    this.catch_();
    this.rest_(dt);
    if (this.tells || this.ops.length) this.tell_();
  };

  /* what has been changed from outside since the last step */
  Phys2D.prototype.heed_ = function () {
    var l = this.bodies, g = this.gravity, i, b, j;
    if (!g || typeof g !== 'object') g = this.gravity = [0, 0];
    if (g[0] !== this.gx || g[1] !== this.gy) {
      this.gx = g[0] = num(g[0], 0); this.gy = g[1] = num(g[1], 0);
      this.wakeAll();
    }
    for (i = 0; i < l.length; i++) l[i].heed_();
    for (i = 0; i < this.joints.length; i++) {
      j = this.joints[i];
      if (!ok(j.length + j.freq + j.damp) || j.length < 0) { j.length = max(0, num(j.length, 0)); j.freq = max(0, num(j.freq, 0)); j.damp = max(0, num(j.damp, 0.3)); }
      // told to do something else?  then whoever it holds had better wake up
      var m = j.motor, s = (j.on ? 1 : 0) + (m ? num(m.speed, 0) * 3.7 + num(m.torque, num(m.force, 0)) * 0.013 : 0) + j.length * 19.1 +
        (j.limits ? num(j.limits[0], 0) * 5.3 - num(j.limits[1], 0) * 7.9 : 0);
      if (s !== j.was) { if (j.was === j.was) { j.a.wake(); if (j.b) j.b.wake(); } j.was = s; }
      else if (j.b && j.a.asleep !== j.b.asleep && j.a.kind === DYNAMIC && j.b.kind === DYNAMIC) { j.a.wake(); j.b.wake(); }
    }
    for (i = 0; i < l.length; i++) {
      b = l[i];
      b.active = b.kind === DYNAMIC ? !b.asleep : b.moved >= this.now || b.vx !== 0 || b.vy !== 0 || b.w !== 0;
    }
  };

  // ============================================================= the solver
  /* What makes a tall stack stand, in the order it was learned the hard way:

       small steps   a step is cut into about ten, and gravity comes in crumbs
       last answer   each begins with the impulses that held things up in the
                     one before
       both points   a box on a box touches at two points, and pressing on one
                     lifts the other, so the two are worked out together
       there & back  the contacts are gone through first to last and then last
                     to first.  Going one way only, a heap with a ring in it
                     (any wall, any pyramid) slowly shakes itself to pieces
       no nagging    an overlap is never put right by pushing, which would be
                     remembered as if it were weight; mend_ moves things apart
                     afterwards without giving them any speed
       blows pass    after a collision the impulse to begin with may be twice
                     the one before it and no more: a blow is not mistaken for
                     weight, and yet a small block under a great one finds out
                     quickly how much it has to bear

     Per contact, in CF: the way out, the friction's arms and mass, how much
     friction, its impulse; the same for rolling; the masses; the two points'
     matrix, and it turned over; bounciness, the blow so far, how fast it came,
     whether it is one now; the belt; how fast gravity brings the two together;
     which of them is underneath; how hard an overlap is worth mending; the load
     as the look began, and a trifle to start from. */
  var NX = 0, NY = 1, TA = 2, TB = 3, MT = 4, MU = 5, JT = 6, RR = 7, MR = 8, JR = 9, MA = 10, MB = 11, JA = 12, JB = 13,
      K11 = 14, K12 = 15, K22 = 16, I11 = 17, I12 = 18, I22 = 19, EL = 20, BLOW = 21, FAST = 22, HOT = 23, BELT = 24, AN = 25, LOW = 26, GIVE = 27, LOAD = 28, SEED = 29,
      P0 = 30, PT = 9, P1 = P0 + PT, CS = P1 + PT;
  /* and per point: the arms on a and b, the impulse, the speed it may still
     close at, the gap as the step began, 1 / mass, how fast they were parting
     then, the impulse of the small step before, and how fast they were closing
     when a blow fell (0: none has).  A contact with one point has it twice, the
     second time weightless. */
  var NA = 0, NB = 1, JN = 2, BI = 3, S0 = 4, KN = 5, ME = 6, PJ = 7, AT = 8;

  Phys2D.prototype.gather_ = function () {
    var h = this.h, l = this.bodies, live = this.live, i, k, b, f, nb = 0, top = this.maxSpeed;
    this.roomB_(l.length + 1);
    var VX = this.VX, VY = this.VY, VW = this.VW, IM = this.IM, II = this.II, DX = this.DX, DY = this.DY, DA = this.DA, DC = this.DC, DS = this.DS;
    var AX = this.AX, AY = this.AY, AW = this.AW, LD = this.LD, AD = this.AD;
    for (i = 0; i < l.length; i++) {
      b = l[i];
      b.idx = 0;                                      // 0 stands for everything that does not move
      if (b.kind === DYNAMIC ? b.asleep : b.kind === STATIC || (b.vx === 0 && b.vy === 0 && b.w === 0)) {
        b.px = b.cx; b.py = b.cy; b.pa = b.a;
        continue;
      }
      k = b.idx = ++nb; live[k] = b;
      f = b.vx * b.vx + b.vy * b.vy; f = f > top * top ? top / sqrt(f) : 1;
      VX[k] = b.vx * f; VY[k] = b.vy * f; VW[k] = lim(b.w, -this.maxSpin, this.maxSpin); IM[k] = b.im; II[k] = b.ii;
      DX[k] = 0; DY[k] = 0; DA[k] = 0; DC[k] = 0; DS[k] = 0; AX[k] = 0; AY[k] = 0; AW[k] = 0; LD[k] = 1; AD[k] = 1;
      if (b.kind !== DYNAMIC) continue;
      AX[k] = this.gx * b.gravityScale + b.fx * b.im; AY[k] = this.gy * b.gravityScale + b.fy * b.im; AW[k] = b.ft * b.ii;
      if (this.field) { f = this.field(b); if (f && ok(f[0]) && ok(f[1])) { AX[k] += f[0]; AY[k] += f[1]; } }
      LD[k] = 1 / (1 + h * b.linearDamp); AD[k] = 1 / (1 + h * b.angularDamp);
    }
    this.nb = nb;
  };

  Phys2D.prototype.prepare_ = function (ratio) {
    var l = this.contacts, m = l.length, i, j, c, nc = 0, nj = 0, last, two, deep = 0;
    this.roomC_(m);
    var CF = this.CF, CI = this.CI, IM = this.IM, II = this.II, VX = this.VX, VY = this.VY, VW = this.VW;
    for (i = 0; i < this.joints.length; i++) {
      j = this.joints[i];
      if (!j.on) j.force = j.twist = j.fx = j.fy = j.fw = 0;
      if (!j.on || !j.alive || IM[j.a.idx] + (j.b ? IM[j.b.idx] : 0) === 0) continue;
      j.ready_(this, ratio); this.held[nj++] = j;
    }
    this.nj = nj;
    // those that touch something fixed come last, and so have the last word
    for (last = 0; last < 2; last++) for (i = 0; i < m; i++) {
      c = l[i];
      if (c.n === 0 || c.sensor || c.off) continue;
      var a = c.a, b = c.b, ia = a.idx, ib = b.idx, ma = IM[ia], mb = IM[ib];
      if (ma + mb === 0 || (ma === 0 || mb === 0) !== (last === 1)) continue;
      if (a.moved >= this.now || b.moved >= this.now) continue;      // a handler has just put it somewhere else
      var ja = II[ia], jb = II[ib], nx = c.nx, ny = c.ny, o = nc * CS, e = nc * 4, p, k, s, na, nb, other;
      nc++; two = c.n > 1;
      CI[e] = ia; CI[e + 1] = ib; CI[e + 2] = c.n; CI[e + 3] = i;
      CF[o] = nx; CF[o + NY] = ny; CF[o + MA] = ma; CF[o + MB] = mb; CF[o + JA] = ja; CF[o + JB] = jb;
      CF[o + MU] = sqrt(a.friction * b.friction); CF[o + EL] = max(a.bounce, b.bounce); CF[o + BELT] = a.belt + b.belt;
      CF[o + BLOW] = 0; CF[o + FAST] = 0; CF[o + HOT] = 0; CF[o + AN] = max(0, (this.AX[ia] - this.AX[ib]) * nx + (this.AY[ia] - this.AY[ib]) * ny);
      CF[o + RR] = max(a.roll * c.p.r, b.roll * c.q.r); CF[o + MR] = ja + jb > 0 ? 1 / (ja + jb) : 0; CF[o + JR] = c.jr * ratio;
      // Shapes with hollows that were made inside one another may never come
      // apart.  Push hard at first, then less, and let them be still.
      s = a.parts.length + b.parts.length > 2 ? max(0, c.deep - 0.5) : 0;
      CF[o + GIVE] = 1 / (1 + 4 * s);
      if (s > 0) { s = 1 / (1 + this.h * 6); this.LD[ia] *= s; this.AD[ia] *= s; this.LD[ib] *= s; this.AD[ib] *= s; }
      // which of them is underneath: 1 it is b, -1 it is a, 0 they are level
      var gx = this.AX[ia] + this.AX[ib], gy = this.AY[ia] + this.AY[ib], g = sqrt(gx * gx + gy * gy);
      CF[o + LOW] = g > 1e-6 ? (gx * nx + gy * ny) / g : 0;
      for (k = 0; k < 2; k++) {
        p = o + (k ? P1 : P0);
        other = k > 0 && two;
        var ax = other ? c.ax1 : c.ax0, ay = other ? c.ay1 : c.ay0, bx = other ? c.bx1 : c.bx0, by = other ? c.by1 : c.by0;
        s = other ? c.s1 : c.s0; na = ax * ny - ay * nx; nb = bx * ny - by * nx;
        if (s < deep) deep = s;
        CF[p + NA] = na; CF[p + NB] = nb; CF[p + S0] = s; CF[p + KN] = 1 / (ma + mb + ja * na * na + jb * nb * nb);
        CF[p + JN] = k > 0 && !two ? 0 : (other ? c.jn1 : c.jn0) * ratio;
        CF[p + BI] = 0; CF[p + PJ] = CF[p + JN]; CF[p + AT] = 0;
        CF[p + ME] = (VX[ib] - VX[ia]) * nx + (VY[ib] - VY[ia]) * ny + VW[ib] * nb - VW[ia] * na;
      }
      CF[o + LOAD] = CF[o + P0 + JN] + CF[o + P1 + JN]; CF[o + SEED] = 2 * g * this.h * max(CF[o + P0 + KN], CF[o + P1 + KN]);
      // friction works at one point: the two are on one line, so one is enough
      k = !two || c.s1 > c.s0 + SKIN ? 0 : (c.s0 > c.s1 + SKIN ? 1 : 0.5);
      na = (c.ax0 * nx + c.ay0 * ny) * (1 - k); nb = (c.bx0 * nx + c.by0 * ny) * (1 - k);
      if (k > 0) { na += (c.ax1 * nx + c.ay1 * ny) * k; nb += (c.bx1 * nx + c.by1 * ny) * k; }
      CF[o + TA] = na; CF[o + TB] = nb; CF[o + MT] = 1 / (ma + mb + ja * na * na + jb * nb * nb); CF[o + JT] = c.jt * ratio;
      if (two) {
        // a trace is added to the diagonal, for when the two are all but one
        var k11 = 1 / CF[o + P0 + KN], k22 = 1 / CF[o + P1 + KN], k12 = ma + mb + ja * CF[o + P0] * CF[o + P1] + jb * CF[o + P0 + NB] * CF[o + P1 + NB];
        s = 1 / (k11 * k22 * 1.001 - k12 * k12);
        CF[o + K11] = k11; CF[o + K12] = k12; CF[o + K22] = k22; CF[o + I11] = k22 * s; CF[o + I12] = -k12 * s; CF[o + I22] = k11 * s;
      } else { CF[o + I11] = CF[o + P0 + KN]; CF[o + I12] = 0; CF[o + I22] = 0; }
    }
    this.nc = nc; this.stats.deepest = -deep;
  };

  /* The start of a small step: how near everything is by now, and the last
     answer put back in */
  Phys2D.prototype.warm_ = function () {
    var inv = 1 / this.h, CF = this.CF, CI = this.CI, VX = this.VX, VY = this.VY, VW = this.VW, DX = this.DX, DY = this.DY, DC = this.DC, DS = this.DS, i, n;
    for (i = 0; i < this.nj; i++) this.held[i].start_(this);
    for (i = 0, n = this.nc; i < n; i++) {
      var o = i * CS, e = i * 4, ia = CI[e], ib = CI[e + 1], nx = CF[o], ny = CF[o + NY], ma = CF[o + MA], mb = CF[o + MB];
      var a0 = CF[o + P0 + JN], a1 = CF[o + P1 + JN], jt = CF[o + JT], jr = CF[o + JR];
      if (CF[o + HOT] > 0) {
        // the last one was a collision: count it, and begin more modestly
        var k = a0 + a1, b0 = 2 * CF[o + P0 + PJ] + CF[o + SEED], b1 = 2 * CF[o + P1 + PJ] + CF[o + SEED];
        if (k > CF[o + LOAD]) CF[o + BLOW] += k - CF[o + LOAD];
        CF[o + HOT] = 0; CF[o + P0 + PJ] = a0; CF[o + P1 + PJ] = a1;
        if (a0 > b0) a0 = b0;
        if (a1 > b1) a1 = b1;
        k = k > 0 ? (a0 + a1) / k : 0; jt *= k; jr *= k;
        CF[o + P0 + JN] = a0; CF[o + P1 + JN] = a1; CF[o + JT] = jt; CF[o + JR] = jr;
      } else { CF[o + P0 + PJ] = a0; CF[o + P1 + PJ] = a1; }
      var na0 = CF[o + P0], nb0 = CF[o + P0 + NB], na1 = CF[o + P1], nb1 = CF[o + P1 + NB], sa = DS[ia], sb = DS[ib];
      var gap = (DX[ib] - DX[ia]) * nx + (DY[ib] - DY[ia]) * ny + DC[ib] * CF[o + TB] - DC[ia] * CF[o + TA];
      // They may close what is left between them, and no more.  A point that
      // carries something and has lifted a hair's breadth is held where it is
      // instead: chasing that hair is what makes a stack shiver.
      var s = CF[o + P0 + S0] + gap + sb * nb0 - sa * na0;
      CF[o + P0 + BI] = s > SLACK || (s > 0 && a0 === 0) ? s * inv : 0;
      s = CF[o + P1 + S0] + gap + sb * nb1 - sa * na1;
      CF[o + P1 + BI] = s > SLACK || (s > 0 && a1 === 0) ? s * inv : 0;
      s = a0 + a1;
      var px = s * nx - jt * ny, py = s * ny + jt * nx;
      if (ma > 0) { VX[ia] -= ma * px; VY[ia] -= ma * py; VW[ia] -= CF[o + JA] * (a0 * na0 + a1 * na1 + jt * CF[o + TA] - jr); }
      if (mb > 0) { VX[ib] += mb * px; VY[ib] += mb * py; VW[ib] += CF[o + JB] * (a0 * nb0 + a1 * nb1 + jt * CF[o + TB] - jr); }
    }
  };

  /* Once through every contact, first to last or (back) last to first.  How far
     out the worst of them was found, in speed, is left in this.wrong: closing,
     or pressed and yet coming apart.  (Both, or things would be quicker to
     press than to let go, and a great weight on a small one would start to
     hop.) */
  Phys2D.prototype.press_ = function (back) {
    var CF = this.CF, CI = this.CI, VX = this.VX, VY = this.VY, VW = this.VW, n = this.nc, worst = 0;
    var i = back ? n - 1 : 0, to = back ? -1 : n, by = back ? -1 : 1;
    for (; i !== to; i += by) {
      var o = i * CS, e = i * 4, ia = CI[e], ib = CI[e + 1], nx = CF[o], ny = CF[o + NY], ma = CF[o + MA], mb = CF[o + MB], ja = CF[o + JA], jb = CF[o + JB];
      var wa = VW[ia], wb = VW[ib], dx = VX[ib] - VX[ia], dy = VY[ib] - VY[ia], vn = dx * nx + dy * ny;
      var a0 = CF[o + P0 + JN], a1 = CF[o + P1 + JN];

      // along: friction, up to so much of what presses
      var ta = CF[o + TA], tb = CF[o + TB], was = CF[o + JT], most = CF[o + MU] * (a0 + a1);
      var now = was - CF[o + MT] * (dy * nx - dx * ny + wb * tb - wa * ta + CF[o + BELT]);
      now = now > most ? most : (now < -most ? -most : now);
      CF[o + JT] = now;
      var t = now - was;
      wa -= ja * t * ta; wb += jb * t * tb;
      if (CF[o + RR] > 0) {
        was = CF[o + JR]; most = CF[o + RR] * (a0 + a1); now = was + CF[o + MR] * (wb - wa);
        now = now > most ? most : (now < -most ? -most : now);
        CF[o + JR] = now; now -= was;
        wa += ja * now; wb -= jb * now;
      }

      // apart: x0 and x1 are to be the impulses at the two points
      var na0 = CF[o + P0], nb0 = CF[o + P0 + NB], c0 = vn + wb * nb0 - wa * na0 + CF[o + P0 + BI], c1 = c0, na1 = 0, nb1 = 0, x0, x1 = 0, two = CI[e + 2] > 1;
      if (!two) {
        x0 = a0 - CF[o + I11] * c0;
        if (x0 < 0) x0 = 0;
      } else {
        na1 = CF[o + P1]; nb1 = CF[o + P1 + NB]; c1 = vn + wb * nb1 - wa * na1 + CF[o + P1 + BI];
        x0 = a0 - CF[o + I11] * c0 - CF[o + I12] * c1; x1 = a1 - CF[o + I12] * c0 - CF[o + I22] * c1;
        if (!(x0 >= 0 && x1 >= 0)) {
          // they cannot both press: one does and the other lifts, or neither
          var k12 = CF[o + K12], b0 = c0 - CF[o + K11] * a0 - k12 * a1, b1 = c1 - k12 * a0 - CF[o + K22] * a1;
          x0 = -b0 * CF[o + P0 + KN]; x1 = 0;
          if (!(x0 >= 0 && k12 * x0 + b1 >= 0)) {
            x0 = 0; x1 = -b1 * CF[o + P1 + KN];
            if (!(x1 >= 0 && k12 * x1 + b0 >= 0)) x1 = 0;
          }
        }
        CF[o + P1 + JN] = x1;
        if (c1 < worst) worst = c1; else if (a1 > 0 && c1 > -worst) worst = -c1;
      }
      CF[o + P0 + JN] = x0;
      var d0 = x0 - a0, d1 = x1 - a1;
      if (c0 < worst) worst = c0; else if (a0 > 0 && c0 > -worst) worst = -c0;
      if (c0 < -JOLT || c1 < -JOLT) {
        // a collision, and not just weight
        CF[o + HOT] = 1;
        was = CF[o + P0 + BI] - c0; now = two ? CF[o + P1 + BI] - c1 : was;
        if (d0 > 0 && CF[o + P0 + AT] === 0) CF[o + P0 + AT] = was;
        if (d1 > 0 && CF[o + P1 + AT] === 0) CF[o + P1 + AT] = now;
        CF[o + FAST] = max(CF[o + FAST], max(was, now));
      }
      wa -= ja * (d0 * na0 + d1 * na1); wb += jb * (d0 * nb0 + d1 * nb1);
      d0 += d1;
      dx = d0 * nx - t * ny; dy = d0 * ny + t * nx;
      if (ma > 0) { VX[ia] -= ma * dx; VY[ia] -= ma * dy; VW[ia] = wa; }
      if (mb > 0) { VX[ib] += mb * dx; VY[ib] += mb * dy; VW[ib] = wb; }
    }
    this.wrong = -worst;
  };

  /* What met fast enough springs apart again.  How fast is what it was as the
     two touched, but never more than they brought to this step and gravity can
     have added: a push that only came through from the other side is not a
     meeting, and nothing may leave with more than it came with. */
  Phys2D.prototype.spring_ = function (dt, h) {
    var CF = this.CF, CI = this.CI, VX = this.VX, VY = this.VY, VW = this.VW;
    for (var i = 0, n = this.nc; i < n; i++) {
      var o = i * CS, e = i * 4, el = CF[o + EL], an = CF[o + AN], two = CI[e + 2] > 1;
      if (el === 0 || CF[o + FAST] < BOUNCE) continue;
      var v0 = Math.min(CF[o + P0 + AT] - an * h, an * dt - CF[o + P0 + ME]), v1 = two ? Math.min(CF[o + P1 + AT] - an * h, an * dt - CF[o + P1 + ME]) : 0;
      if (v0 < BOUNCE && v1 < BOUNCE) continue;
      var ia = CI[e], ib = CI[e + 1], nx = CF[o], ny = CF[o + NY], na0 = CF[o + P0], nb0 = CF[o + P0 + NB], na1 = CF[o + P1], nb1 = CF[o + P1 + NB];
      var vn = (VX[ib] - VX[ia]) * nx + (VY[ib] - VY[ia]) * ny, a0 = CF[o + P0 + JN], a1 = CF[o + P1 + JN];
      var c0 = vn + VW[ib] * nb0 - VW[ia] * na0 - (v0 < BOUNCE ? 0 : el * v0), c1 = vn + VW[ib] * nb1 - VW[ia] * na1 - (v1 < BOUNCE ? 0 : el * v1);
      var d0 = -CF[o + I11] * c0 - CF[o + I12] * c1, d1 = -CF[o + I12] * c0 - CF[o + I22] * c1;
      if (a0 + d0 < 0 || a1 + d1 < 0) {
        // only one of the two does
        d0 = v0 >= v1 ? max(0, -CF[o + P0 + KN] * c0) : -a0;
        d1 = !two ? 0 : (v0 < v1 ? max(0, -CF[o + P1 + KN] * c1) : -a1);
      }
      CF[o + HOT] = 1; CF[o + P0 + JN] = a0 + d0; CF[o + P1 + JN] = a1 + d1;
      VW[ia] -= CF[o + JA] * (d0 * na0 + d1 * na1); VW[ib] += CF[o + JB] * (d0 * nb0 + d1 * nb1);
      d0 += d1;
      VX[ia] -= CF[o + MA] * d0 * nx; VY[ia] -= CF[o + MA] * d0 * ny;
      VX[ib] += CF[o + MB] * d0 * nx; VY[ib] += CF[o + MB] * d0 * ny;
    }
  };

  /* Move a body without giving it any speed */
  Phys2D.prototype.nudge_ = function (i, x, y, a) {
    if (i === 0) return;
    this.DX[i] += x; this.DY[i] += y;
    if (a !== 0) { this.DA[i] += a; turn(this.DA[i]); this.DC[i] = CSN[0] - 1; this.DS[i] = CSN[1]; }
  };
  Phys2D.prototype.mend_ = function (most, back) {
    var CF = this.CF, CI = this.CI, DX = this.DX, DY = this.DY, DC = this.DC, DS = this.DS, n = this.nc, i, z;
    for (z = 0; z < this.nj; z++) this.held[back ? this.nj - 1 - z : z].mend_(this);
    for (z = 0; z < n; z++) {
      i = back ? n - 1 - z : z;
      var o = i * CS, e = i * 4, ia = CI[e], ib = CI[e + 1], nx = CF[o], ny = CF[o + NY];
      for (var k = CI[e + 2], p = o + P0; k > 0; k--, p += PT) {
        var na = CF[p], nb = CF[p + NB];
        var s = CF[p + S0] + (DX[ib] - DX[ia]) * nx + (DY[ib] - DY[ia]) * ny + DC[ib] * CF[o + TB] - DC[ia] * CF[o + TA] + DS[ib] * nb - DS[ia] * na + SLOP;
        if (s >= 0) continue;
        // Where it is deep, the one underneath stands firm: a heap is put right
        // from the bottom up, and not by squeezing the bottom flatter
        var firm = lim(-s * 40 - 0.2, 0, 0.9) * CF[o + LOW], fa = firm < 0 ? 1 + firm : 1, fb = firm > 0 ? 1 - firm : 1;
        var ma = CF[o + MA] * fa, mb = CF[o + MB] * fb, ja = CF[o + JA] * fa, jb = CF[o + JB] * fb;
        s *= -MEND;
        if (s > most) s = most;
        s *= CF[o + GIVE];
        s /= ma + mb + ja * na * na + jb * nb * nb;
        if (ma > 0) this.nudge_(ia, -ma * s * nx, -ma * s * ny, -ja * s * na);
        if (mb > 0) this.nudge_(ib, mb * s * nx, mb * s * ny, jb * s * nb);
      }
    }
  };

  Phys2D.prototype.solve_ = function (sub, h) {
    var dt = sub * h, i, k, b;
    this.h = h;
    this.gather_();
    this.prepare_(this.hWas > 0 ? h / this.hWas : 1);
    this.hWas = h;
    var nb = this.nb, nj = this.nj, VX = this.VX, VY = this.VY, VW = this.VW, DX = this.DX, DY = this.DY, DA = this.DA, DC = this.DC, DS = this.DS;
    var AX = this.AX, AY = this.AY, AW = this.AW, LD = this.LD, AD = this.AD, live = this.live, held = this.held;
    for (k = 0; k < sub; k++) {
      for (i = 1; i <= nb; i++) { VX[i] = (VX[i] + AX[i] * h) * LD[i]; VY[i] = (VY[i] + AY[i] * h) * LD[i]; VW[i] = (VW[i] + AW[i] * h) * AD[i]; }
      this.warm_();
      for (i = 0; i < nj; i++) held[i].hold_(this);
      this.press_(false); this.press_(true);
      for (i = nj - 1; i >= 0; i--) held[i].hold_(this);
      // a great weight coming down on a small thing takes longer to work out
      for (b = 0; b < AGAIN && this.wrong > RUSH; b++) {
        for (i = 0; i < nj; i++) held[i].hold_(this);
        this.press_(false); this.press_(true);
        for (i = nj - 1; i >= 0; i--) held[i].hold_(this);
      }
      for (i = 0; i < nj; i++) held[i].count_();
      for (i = 1; i <= nb; i++) {
        DX[i] += VX[i] * h; DY[i] += VY[i] * h; DA[i] += VW[i] * h;
        turn(DA[i]); DC[i] = CSN[0] - 1; DS[i] = CSN[1];
      }
    }
    this.spring_(dt, h);
    b = lim(num(this.posIterations, 3), 0, 20) | 0;
    if (this.stats.deepest > 0.05) b *= 2;
    for (k = 0; k < b; k++) this.mend_(PUSH * dt / b, k & 1);
    this.store_(dt);
    // and everything where it has got to
    var fast = 0, top = this.maxSpeed, whirl = this.maxSpin;
    for (i = 1; i <= nb; i++) {
      b = live[i];
      var vx = VX[i], vy = VY[i], v = vx * vx + vy * vy;
      if (v > top * top) { v = top / sqrt(v); vx *= v; vy *= v; v = top * top; }
      if (v > fast) fast = v;
      b.vx = vx; b.vy = vy; b.w = lim(VW[i], -whirl, whirl);
      b.px = b.cx; b.py = b.cy; b.pa = b.a;
      b.cx += DX[i]; b.cy += DY[i]; b.a += DA[i];
      this.home_(b);
    }
    this.stats.fastest = sqrt(fast);
  };
  /* the rest of a body's pose from its centre of mass and angle */
  Phys2D.prototype.home_ = function (b) {
    turn(b.a); b.c = CSN[0]; b.s = CSN[1];
    b.x = b.cx - (b.c * b.lx - b.s * b.ly); b.y = b.cy - (b.s * b.lx + b.c * b.ly);
    b.x_ = b.x; b.y_ = b.y; b.a_ = b.a;
    lay(b);
  };
  Phys2D.prototype.store_ = function (dt) {
    var CF = this.CF, CI = this.CI, l = this.contacts, i, j, e, hits = this.fns.hit.length > 0, inv = 1 / this.span, done = this.left === 0;
    for (i = 0; i < this.nc; i++) {
      var o = i * CS, c = l[CI[i * 4 + 3]], a0 = CF[o + P0 + JN], a1 = CF[o + P1 + JN], k = 1;
      if ((CF[o + P0 + S0] < CF[o + P1 + S0] ? CF[o + P0 + S0] : CF[o + P1 + S0]) < -0.05) c.deep += dt; else c.deep = 0;
      if (CF[o + HOT] > 0) {
        k = a0 + a1;
        if (k > CF[o + LOAD]) CF[o + BLOW] += k - CF[o + LOAD];
        a0 = Math.min(a0, 2 * CF[o + P0 + PJ] + CF[o + SEED]); a1 = Math.min(a1, 2 * CF[o + P1 + PJ] + CF[o + SEED]);
        k = k > 0 ? (a0 + a1) / k : 0;
      }
      c.jn0 = a0; c.jn1 = a1; c.jt = CF[o + JT] * k; c.jr = CF[o + JR] * k;
      k = CF[o + BLOW];
      if (hits && k > 0 && k >= this.hitMin) { e = this.where_(this.note_('hit', c.a, c.b), c); e.impulse = k; e.speed = CF[o + FAST]; }
    }
    k = Math.min(1, this.span * 60);
    for (i = 0; i < this.nj; i++) {
      j = this.held[i];
      // Over the last sixtieth of a second, however long a step or a look is:
      // or a weld would be weaker for something fast going by
      var x = j.fx + (j.px * inv - j.fx) * k, y = j.fy + (j.py * inv - j.fy) * k;
      j.force = sqrt(x * x + y * y); j.twist = Math.abs(j.fw + (j.pw * inv - j.fw) * k);
      if (done) { j.fx = x; j.fy = y; j.fw += (j.pw * inv - j.fw) * k; }
      if (!(j.force > j.breakForce || j.twist > j.breakTorque) || !j.alive) continue;
      j.broken = true; j.alive = false;
      this.ops.push({ op: 'drop', it: j });
      e = this.note_('break', j, null);
      if (e) { var p = j.ends(); e.x = (p[0] + p[2]) / 2; e.y = (p[1] + p[3]) / 2; e.force = j.force; }
    }
    this.stats.bodies = this.bodies.length; this.stats.contacts = this.nc; this.stats.joints = this.joints.length;
  };

  // =========================================================== fast things
  /* Anything that moved far enough in this step to have gone through something
     is taken back along its path and put where it first met it; the next step
     finds the two touching, at full speed, and does the rest.  Fast things are
     looked after where fixed things are concerned, bullets with everything. */
  function blank(pts) { return new Part(null, { pts: pts, r: 0, x: 0, y: 0 }); }
  var ONE = blank(new Float64Array(64)), TWO = blank(new Float64Array(64)), PANE = blank([0, 0, 1, 0, 1, 1, 0, 1]);
  PANE.m.set([0, -1, 1, 0, 0, 1, -1, 0]);
  function spare(s, p) { if (p.n > s.v.length) { s.v = new Float64Array(p.n); s.m = new Float64Array(p.n); s.d = new Float64Array(p.n >> 1); } s.n = p.n; s.r = p.r; }

  /* how far apart two parts are at least; HIT[1], HIT[2] is the way from p to q */
  function gapOf(p, q) {
    var s, t, a, b, v, w, x, y;
    if (p.n === 2) { nearest(q, p.v[0], p.v[1]); HIT[1] = -HIT[1]; HIT[2] = -HIT[2]; return HIT[0] - p.r - q.r; }
    if (q.n === 2) { nearest(p, q.v[0], q.v[1]); return HIT[0] - p.r - q.r; }
    if (p.n === 4 && q.n === 4) {
      v = p.v; w = q.v;
      lines(v[0], v[1], v[2], v[3], w[0], w[1], w[2], w[3]);
      x = w[0] + (w[2] - w[0]) * ALONG[1] - v[0] - (v[2] - v[0]) * ALONG[0]; y = w[1] + (w[3] - w[1]) * ALONG[1] - v[1] - (v[3] - v[1]) * ALONG[0];
      s = sqrt(x * x + y * y);
      if (s > 1e-6) { HIT[1] = x / s; HIT[2] = y / s; }
      return s - p.r - q.r;
    }
    apart(p, q); s = FAR[0]; a = SIDE[0]; apart(q, p); t = FAR[0]; b = SIDE[0];
    if (s >= t) { HIT[1] = p.m[a]; HIT[2] = p.m[a + 1]; } else { HIT[1] = -q.m[b]; HIT[2] = -q.m[b + 1]; s = t; }
    return s - p.r - q.r;
  }
  function pose(p, b, t, into) { turn(b.pa + (b.a - b.pa) * t); place(p, into, b.px + (b.cx - b.px) * t, b.py + (b.cy - b.py) * t, CSN[0], CSN[1]); }
  /* When (0..1) part p of a first runs into part q of b, both going from where
     they were to where they are; 2 if never.  Far apart, it is safe to look a
     long way ahead; near, a little. */
  function first(p, a, q, b) {
    var t = 0, x = b.cx - b.px - a.cx + a.px, y = b.cy - b.py - a.cy + a.py, spin = Math.abs(a.a - a.pa) * p.arm + Math.abs(b.a - b.pa) * q.arm;
    spare(ONE, p); spare(TWO, q);
    for (var i = 0; i < 40; i++) {
      pose(p, a, t, ONE); pose(q, b, t, TWO);
      var gap = gapOf(ONE, TWO) + 0.006, close = spin - x * HIT[1] - y * HIT[2];
      if (gap < 0.001) { if (i > 0) return t; break; }
      if (close <= gap * (1 - t)) return 2;
      t += gap / close;
      if (t >= 1) return 2;
    }
    // They began the step together, so the contact should have held them; or
    // they are all but touching, and turning, and there is no end to it.  At
    // least the middle of the one must not go through the other.
    if (a.px === a.cx && a.py === a.cy) return 2;
    pose(q, b, t, TWO);
    x *= t - 1; y *= t - 1;
    return cast(TWO, a.px + (a.cx - a.px) * t, a.py + (a.cy - a.py) * t, x, y, 0) ? max(0, t + (1 - t) * HIT[0] - 0.01) : 2;
  }

  Phys2D.prototype.catch_ = function () {
    var live = this.live, n = this.nb, all = this.bodies, i, j, k, l, b, o, p, q, t, best;
    for (i = 1; i <= n; i++) {
      b = live[i];
      if (b.kind !== DYNAMIC || b.sensor || !b.alive) continue;
      var dx = b.cx - b.px, dy = b.cy - b.py, go = sqrt(dx * dx + dy * dy) + Math.abs(b.a - b.pa) * b.arm;
      if (go < b.core * 0.5) continue;
      best = 2;
      for (j = 0; j < all.length; j++) {
        o = all[j];
        if (o === b || o.sensor || (o.kind === DYNAMIC && !b.bullet) || !(o.mask & b.group) || !(b.mask & o.group)) continue;
        for (k = 0; k < b.parts.length; k++) for (l = 0; l < o.parts.length; l++) {
          // the boxes round the two paths
          p = b.parts[k]; q = o.parts[l];
          var ex = o.cx - o.px, ey = o.cy - o.py, r = Math.abs(b.a - b.pa) * p.arm + Math.abs(o.a - o.pa) * q.arm;
          if (p.x0 - (dx > 0 ? dx : 0) - r > q.x1 + (ex < 0 ? -ex : 0) || p.x1 - (dx < 0 ? dx : 0) + r < q.x0 - (ex > 0 ? ex : 0) ||
              p.y0 - (dy > 0 ? dy : 0) - r > q.y1 + (ey < 0 ? -ey : 0) || p.y1 - (dy < 0 ? dy : 0) + r < q.y0 - (ey > 0 ? ey : 0)) continue;
          t = first(p, b, q, o);
          if (t < best && !this.letBy_(b, o)) best = t;
        }
      }
      if (best > 1) continue;
      b.cx = b.px + dx * best; b.cy = b.py + dy * best; b.a = b.pa + (b.a - b.pa) * best;
      this.home_(b);
    }
  };
  /* are these two allowed to pass through each other? */
  Phys2D.prototype.letBy_ = function (a, b) {
    var i, l = a.joints;
    for (i = 0; i < l.length; i++) if (l[i].on && !l[i].collide && (l[i].a === b || l[i].b === b)) return true;
    for (i = 0, l = this.contacts; i < l.length; i++) if (l[i].off && ((l[i].a === a && l[i].b === b) || (l[i].a === b && l[i].b === a))) return true;
    return !!this.filter && this.filter(a, b) === false;
  };

  // ================================================================== sleep
  /* A heap sleeps when all of it has been still for a while, and wakes all at
     once.  Nothing in it moves at all in between. */
  function root(U, i) { while (U[i] !== i) { U[i] = U[U[i]]; i = U[i]; } return i; }
  function tie(U, a, b) { a = root(U, a); b = root(U, b); if (a < b) U[b] = a; else U[a] = b; }
  Phys2D.prototype.rest_ = function (dt) {
    var live = this.live, n = this.nb, i, b, v, a, c, awake = 0, any = false;
    for (i = 1; i <= n; i++) {
      b = live[i];
      if (b.kind !== DYNAMIC) continue;
      awake++;
      v = b.w * b.reach;
      if (b.vx * b.vx + b.vy * b.vy + v * v > CALM * CALM) b.still = 0; else { b.still += dt; if (b.still >= NAP) any = true; }
    }
    this.stats.awake = awake;
    if (!any || !this.sleeping) return;
    var U = this.UF, S = this.ST, CI = this.CI, IM = this.IM, j;
    for (i = 1; i <= n; i++) { U[i] = i; S[i] = live[i].kind === DYNAMIC ? live[i].still : 0; }
    for (i = 0; i < this.nc; i++) {
      a = CI[i * 4]; c = CI[i * 4 + 1];
      if (IM[a] > 0 && IM[c] > 0) tie(U, a, c);
      else if (a && c) S[IM[a] > 0 ? a : c] = 0;       // riding on something that moves
    }
    for (i = 0; i < this.nj; i++) {
      j = this.held[i]; a = j.ia; c = j.ib;
      if (IM[a] > 0 && IM[c] > 0) tie(U, a, c);
      else if (a && c) S[IM[a] > 0 ? a : c] = 0;
      if (j.speed !== 0 && j.power > 0) S[IM[a] > 0 ? a : c] = 0;
    }
    for (i = 1; i <= n; i++) if (IM[i] > 0) { a = root(U, i); if (S[i] < S[a]) S[a] = S[i]; }
    for (i = 1; i <= n; i++) {
      if (IM[i] === 0 || S[a = root(U, i)] < NAP) continue;
      b = live[i];
      b.asleep = true; b.active = false; b.isle = live[a].id; b.vx = 0; b.vy = 0; b.w = 0; b.px = b.cx; b.py = b.cy; b.pa = b.a;
      this.stats.awake--;
    }
  };

  // ================================================================= asking
  Phys2D.prototype.ray = function (x0, y0, x1, y1, filter, out) {
    var l = this.bodies, dx = x1 - x0, dy = y1 - y0, best = 1, hit = null, i, j, b, p, nx = 0, ny = 0;
    if (!ok(dx) || !ok(dy)) return null;
    var lx = Math.min(x0, x1), hx = max(x0, x1), ly = Math.min(y0, y1), hy = max(y0, y1);
    for (i = 0; i < l.length; i++) {
      b = l[i];
      if (!b.alive || (b.sensor && !filter)) continue;
      if (b.x !== b.x_ || b.y !== b.y_ || b.a !== b.a_) b.heed_();
      for (j = 0; j < b.parts.length; j++) {
        p = b.parts[j];
        if (p.x0 > hx || p.x1 < lx || p.y0 > hy || p.y1 < ly || !cast(p, x0, y0, dx, dy, 0) || HIT[0] > best || (hit && HIT[0] === best)) continue;
        var t = HIT[0], mx = HIT[1], my = HIT[2];
        if (filter && filter(b) === false) break;
        best = t; hit = b; nx = mx; ny = my;
      }
    }
    if (!hit) return null;
    out = out || {};
    out.body = hit; out.x = x0 + dx * best; out.y = y0 + dy * best; out.nx = nx; out.ny = ny; out.t = best;
    return out;
  };
  function each(w, x0, y0, x1, y1, test, out) {
    for (var i = 0, l = w.bodies; i < l.length; i++) {
      var b = l[i];
      if (!b.alive) continue;
      if (b.x !== b.x_ || b.y !== b.y_ || b.a !== b.a_) b.heed_();
      for (var j = 0; j < b.parts.length; j++) {
        var p = b.parts[j];
        if (p.x0 <= x1 && p.x1 >= x0 && p.y0 <= y1 && p.y1 >= y0 && test(p)) { out.push(b); break; }
      }
    }
    return out;
  }
  Phys2D.prototype.at = function (x, y) {
    if (!ok(x) || !ok(y)) return [];
    return each(this, x, y, x, y, function (p) { nearest(p, x, y); return HIT[0] <= p.r; }, []);
  };
  Phys2D.prototype.box = function (x0, y0, x1, y1) {
    var lx = Math.min(x0, x1), hx = max(x0, x1), ly = Math.min(y0, y1), hy = max(y0, y1);
    if (!ok(lx) || !ok(hx) || !ok(ly) || !ok(hy)) return [];
    PANE.v.set([lx, ly, hx, ly, hx, hy, lx, hy]); PANE.d.set([-ly, hx, hy, -lx]);
    return each(this, lx, ly, hx, hy, function (p) { return gapOf(PANE, p) <= 0; }, []);
  };

  // ================================================================== extras
  /* The path a body alone in the air will take, by the same sums the step does,
     so the dots of an aim are where the shot will go: {x, y, vx, vy, r,
     linearDamp, gravityScale}.  A point for every step of ``dt`` (a sixtieth),
     or every so many. */
  Phys2D.prototype.flight = function (o, seconds, dt, every) {
    o = o || {};
    dt = dt > 0 && dt <= 0.5 ? dt : 1 / 60; every = max(1, num(every, 1) | 0);
    var out = [], steps = Math.min(3600, Math.round(num(seconds, 2) / dt)), sub = lim(Math.round(dt * 60 * num(this.iterations, 10)), 1, 600), h = dt / sub, top = this.maxSpeed;
    var b = { x: num(o.x, 0), y: num(o.y, 0), a: 0, vx: num(o.vx, 0), vy: num(o.vy, 0), w: 0, r: num(o.r, 0.5), mass: num(o.mass, 1),
              data: o.data, gravityScale: num(o.gravityScale, 1) };
    var g = this.gravity || [], gx = num(g[0], 0), gy = num(g[1], 0), k = 1 / (1 + h * max(0, num(o.linearDamp, 0))), core = max(0.12, b.r * 0.5), often = max(1, floor(LONG / h));
    for (var i = 1; i <= steps; i++) {
      for (var left = sub, n; left > 0; left -= n) {
        var ax = gx * b.gravityScale, ay = gy * b.gravityScale, f = this.field ? this.field(b) : null, dx = 0, dy = 0, v = sqrt(b.vx * b.vx + b.vy * b.vy) * h;
        if (f && ok(f[0]) && ok(f[1])) { ax += f[0]; ay += f[1]; }
        n = v * often > core ? max(2, floor(core / v)) : often;
        if (n > left - 2) n = left;
        for (var j = 0; j < n; j++) { b.vx = (b.vx + ax * h) * k; b.vy = (b.vy + ay * h) * k; dx += b.vx * h; dy += b.vy * h; }
        b.x += dx; b.y += dy;
        v = b.vx * b.vx + b.vy * b.vy;
        if (v > top * top) { v = top / sqrt(v); b.vx *= v; b.vy *= v; }
      }
      if (i % every === 0) out.push(b.x, b.y);
    }
    return out;
  };

  Phys2D.prototype.blast = function (x, y, r, impulse, filter) {
    var l = this.bodies.slice(), hit = [];
    if (!ok(x) || !ok(y) || !(r > 0) || !ok(impulse)) return hit;
    for (var i = 0; i < l.length; i++) {
      var b = l[i], best = 1e9, nx = 0, ny = 1, p, s;
      if (b.kind !== DYNAMIC || b.sensor || !b.alive || (filter && filter(b) === false)) continue;
      for (var j = 0; j < b.parts.length; j++) {
        p = b.parts[j]; nearest(p, x, y); s = HIT[0] - p.r;
        if (s < best) { best = s; nx = -HIT[1]; ny = -HIT[2]; }
      }
      if (best >= r) continue;
      // at the nearest point of it, and away from the middle of the bang
      var px = x + nx * max(0, best), py = y + ny * max(0, best);
      if (best <= 0) { nx = b.cx - x; ny = b.cy - y; s = sqrt(nx * nx + ny * ny); if (s > 1e-6) { nx /= s; ny /= s; } else { nx = 0; ny = 1; } px = b.cx; py = b.cy; }
      s = impulse * (1 - max(0, best) / r) * Math.min(1, b.reach);
      b.push(nx * s, ny * s, px, py);
      hit.push(b);
    }
    return hit;
  };

  /* Who carries what, found without moving anything: gravity comes on for a
     moment, the solver answers, the speeds are thrown away and the impulses
     kept, over and over until they are the ones that hold everything up.  What
     still falls after that has nothing under it. */
  Phys2D.prototype.settle = function (rounds) {
    if (this.busy) return [];
    var i, k, b, v, worst = 1, loose = [];
    this.heed_();
    this.now++;
    this.sweep_(1 / 60); this.meet_(1 / 60);
    this.h = 1 / (60 * lim(num(this.iterations, 10), 1, 60));
    this.gather_();
    this.prepare_(this.hWas > 0 ? this.h / this.hWas : 1);
    this.hWas = this.h;
    var h = this.h, nb = this.nb, nj = this.nj, VX = this.VX, VY = this.VY, VW = this.VW, IM = this.IM, AX = this.AX, AY = this.AY, live = this.live;
    for (k = 1, rounds = lim(num(rounds, 800), 1, 5000); k <= rounds && worst > 0.01; k++) {
      for (i = 1; i <= nb; i++) if (IM[i] > 0) { VX[i] = AX[i] * h; VY[i] = AY[i] * h; VW[i] = 0; }
      this.warm_();
      for (i = 0; i < nj; i++) this.held[i].hold_(this);
      this.press_(false); this.press_(true);
      for (i = nj - 1; i >= 0; i--) this.held[i].hold_(this);
      if (k % 20 && k < rounds) continue;
      for (i = 1, worst = 0; i <= nb; i++) {
        if (IM[i] === 0) continue;
        // how much of its weight is not carried yet
        v = (Math.abs(VX[i]) + Math.abs(VY[i]) + Math.abs(VW[i]) * live[i].reach) / (h * (Math.abs(AX[i]) + Math.abs(AY[i])) + 1e-9);
        live[i].still = v < 0.1 ? NAP : 0;
        if (v > worst) worst = v;
      }
    }
    for (i = 1; i <= nb; i++) { b = live[i]; if (IM[i] > 0 && b.still === 0) loose.push(b); }
    for (i = 0; i < nj; i++) { v = this.held[i]; v.px = v.py = v.pw = v.fx = v.fy = v.fw = 0; }      // nothing has been pulled at yet
    this.span = h; this.left = 1;
    this.store_(h);
    this.tell_();
    return loose;
  };

  // ========================================================= back in time
  /* Everything there is, in a row of numbers and the lists of who is who.  The
     same snapshot can be loaded as often as you like. */
  var KEEP = ['x', 'y', 'a', 'vx', 'vy', 'w', 'cx', 'cy', 'px', 'py', 'pa', 'fx', 'fy', 'ft', 'still', 'isle', 'moved', 'kind', 'group', 'mask', 'size',
              'density', 'friction', 'bounce', 'roll', 'belt', 'linearDamp', 'angularDamp', 'gravityScale'];
  var KEEPC = ['n', 'k0', 'k1', 'nx', 'ny', 'ax0', 'ay0', 'bx0', 'by0', 's0', 'jn0', 'ax1', 'ay1', 'bx1', 'by1', 's1', 'jn1', 'jt', 'jr', 'deep'];
  var KEEPJ = ['length', 'freq', 'damp', 'breakForce', 'breakTorque', 'force', 'twist', 'fx', 'fy', 'fw',
               'jx', 'jy', 'jw', 'jm', 'jl', 'ju', 'js', 'lax', 'lay', 'lbx', 'lby', 'rest', 'ux', 'uy'];

  Phys2D.prototype.save = function () {
    var B = this.bodies, C = this.contacts, J = this.joints, i, j, o = 0, b, c, s = {
      bodies: B.slice(), joints: J.slice(), p: [], q: [], motors: [], limits: [], was: [],
      num: new Float64Array(B.length * (KEEP.length + 1) + C.length * (KEEPC.length + 1) + J.length * (KEEPJ.length + 1)),
      gravity: [this.gx, this.gy], ids: this.ids, partIds: this.partIds, now: this.now, hWas: this.hWas, iterations: this.iterations, posIterations: this.posIterations
    }, N = s.num;
    for (i = 0; i < B.length; i++) {
      b = B[i];
      for (j = 0; j < KEEP.length; j++) N[o++] = b[KEEP[j]];
      N[o++] = (b.asleep ? 1 : 0) + (b.sensor ? 2 : 0) + (b.bullet ? 4 : 0) + (b.fixedAngle ? 8 : 0);
    }
    for (i = 0; i < C.length; i++) {
      c = C[i];
      s.p.push(c.p); s.q.push(c.q);
      for (j = 0; j < KEEPC.length; j++) N[o++] = c[KEEPC[j]];
      N[o++] = (c.on ? 1 : 0) + (c.off ? 2 : 0) + (c.sensor ? 4 : 0);
    }
    for (i = 0; i < J.length; i++) {
      c = J[i];
      for (j = 0; j < KEEPJ.length; j++) N[o++] = c[KEEPJ[j]];
      N[o++] = (c.on ? 1 : 0) + (c.collide ? 2 : 0);
      s.motors.push(c.motor ? { speed: c.motor.speed, torque: c.motor.torque, force: c.motor.force } : null);
      s.limits.push(c.limits ? [c.limits[0], c.limits[1]] : null);
      s.was.push(c.was);
    }
    return s;
  };

  Phys2D.prototype.load = function (s) {
    if (!s || !s.bodies || !s.num) return false;
    if (this.busy) { this.ops.push({ op: 'load', it: s }); return true; }
    var B = this.bodies, C = this.contacts, J = this.joints, N = s.num, i, j, o = 0, b, c, f;
    for (i = 0; i < B.length; i++) B[i].alive = false;
    for (i = 0; i < J.length; i++) J[i].alive = false;
    for (i = 0; i < C.length; i++) this.scrap_(C[i]);
    B.length = C.length = J.length = this.ord.length = this.ops.length = 0; this.tells = 0;
    for (i = 0; i < s.bodies.length; i++) {
      b = s.bodies[i];
      b.alive = true; b.joints.length = 0;
      j = b.size;
      for (f = 0; f < KEEP.length; f++) b[KEEP[f]] = N[o++];
      f = N[o++];
      b.asleep = !!(f & 1); b.sensor = !!(f & 2); b.bullet = !!(f & 4); b.fixedAngle = !!(f & 8);
      b.type = NAMES[b.kind]; b.active = !b.asleep; b.idx = 0;
      if (b.size !== j) cut(b);
      b.weigh_();
      b.x_ = b.x; b.y_ = b.y; b.a_ = b.a; b.ox = b.cx; b.oy = b.cy; b.oa = b.a;
      turn(b.a); b.c = CSN[0]; b.s = CSN[1];
      lay(b);
      B.push(b);
      for (j = 0; j < b.parts.length; j++) this.ord.push(b.parts[j]);
    }
    for (i = 0; i < s.p.length; i++) {
      c = this.pool.length ? this.pool.pop() : new Contact();
      c.p = s.p[i]; c.q = s.q[i]; c.a = c.p.body; c.b = c.q.body; c.seen = c.done = 0;
      for (j = 0; j < KEEPC.length; j++) c[KEEPC[j]] = N[o++];
      f = N[o++];
      c.on = !!(f & 1); c.off = !!(f & 2); c.sensor = !!(f & 4);
      C.push(c);
    }
    for (i = 0; i < s.joints.length; i++) {
      c = s.joints[i];
      c.alive = true; c.broken = false;
      for (j = 0; j < KEEPJ.length; j++) c[KEEPJ[j]] = N[o++];
      f = N[o++];
      c.on = !!(f & 1); c.collide = !!(f & 2);
      f = s.motors[i];
      if (!f) c.motor = null; else { if (!c.motor) c.motor = {}; c.motor.speed = f.speed; c.motor.torque = f.torque; c.motor.force = f.force; }
      f = s.limits[i];
      if (!f) c.limits = null; else { if (!c.limits) c.limits = [0, 0]; c.limits[0] = f[0]; c.limits[1] = f[1]; }
      c.was = s.was[i];
      J.push(c); c.a.joints.push(c);
      if (c.b) c.b.joints.push(c);
    }
    this.gx = s.gravity[0]; this.gy = s.gravity[1]; this.gravity = [this.gx, this.gy];
    this.ids = s.ids; this.partIds = s.partIds; this.now = s.now; this.hWas = s.hWas; this.iterations = s.iterations; this.posIterations = s.posIterations;
    this.mess = this.stale = true; this.epoch++;
    return true;
  };

  /* one number for the whole state: two worlds with the same one are the same */
  Phys2D.prototype.hash = function () {
    var u = new Uint32Array(this.save().num.buffer), h = 2166136261;
    for (var i = 0; i < u.length; i++) h = Math.imul(h ^ u[i], 16777619) ^ (h >>> 13);
    return h >>> 0;
  };

  // ================================================================ looking
  /* Bodies, contacts and joints as lines.  scale is pixels a unit; (ox, oy) is
     where the world's origin falls on the canvas.  Asleep is grey. */
  Phys2D.prototype.draw = function (ctx, scale, ox, oy) {
    var i, j, k, b, p, c, e;
    function X(x) { return ox + x * scale; }
    function Y(y) { return oy - y * scale; }
    ctx.save();
    ctx.lineWidth = 1.5; ctx.lineJoin = 'round';
    for (i = 0; i < this.bodies.length; i++) {
      b = this.bodies[i];
      ctx.strokeStyle = b.sensor ? '#ffd95e' : (b.kind === STATIC ? '#7dff9a' : (b.kind === KINEMATIC ? '#7ad8ff' : (b.asleep ? '#8a97ba' : '#ff8a5a')));
      ctx.fillStyle = ctx.strokeStyle + '44';
      for (j = 0; j < b.parts.length; j++) {
        p = b.parts[j];
        ctx.beginPath();
        if (p.n === 2) { ctx.arc(X(p.v[0]), Y(p.v[1]), p.r * scale, 0, PI * 2); ctx.moveTo(X(p.v[0]), Y(p.v[1])); ctx.lineTo(X(p.v[0] + b.c * p.r), Y(p.v[1] + b.s * p.r)); }
        else for (k = 0; k < p.n; k += 2) {
          // round the corner from one side's normal to the next
          e = k ? k - 2 : p.n - 2;
          ctx.lineTo(X(p.v[k] + p.m[e] * p.r), Y(p.v[k + 1] + p.m[e + 1] * p.r));
          ctx.lineTo(X(p.v[k] + p.m[k] * p.r), Y(p.v[k + 1] + p.m[k + 1] * p.r));
        }
        if (p.n > 2) ctx.closePath();
        ctx.fill(); ctx.stroke();
      }
    }
    ctx.fillStyle = '#ff3b4e';
    for (i = 0; i < this.contacts.length; i++) {
      c = this.contacts[i];
      if (c.n > 0) ctx.fillRect(X(c.b.cx + c.bx0) - 1.5, Y(c.b.cy + c.by0) - 1.5, 3, 3);
      if (c.n > 1) ctx.fillRect(X(c.b.cx + c.bx1) - 1.5, Y(c.b.cy + c.by1) - 1.5, 3, 3);
    }
    ctx.strokeStyle = '#ffffff';
    for (i = 0; i < this.joints.length; i++) {
      e = this.joints[i].ends();
      ctx.beginPath(); ctx.moveTo(X(e[0]), Y(e[1])); ctx.lineTo(X(e[2]), Y(e[3])); ctx.stroke();
      ctx.strokeRect(X(e[0]) - 2, Y(e[1]) - 2, 4, 4);
    }
    ctx.restore();
  };

  Phys2D.Body = Body; Phys2D.Joint = Joint;
  PK.Phys2D = Phys2D;
})(typeof window !== 'undefined' ? window : globalThis);
