#!/usr/bin/env node
/* Contact sheets of the prop kit (static/js/pocket/kit*.js), for looking at
   it rather than at its numbers -- and the numbers' own check.

     node tools/pocket/kitsheet.js                     every prop, on numbered sheets
     node tools/pocket/kitsheet.js --only oak,cottage  some of them
     node tools/pocket/kitsheet.js --tag food          all with a tag (or two: "food small")
     node tools/pocket/kitsheet.js --only bus --turns  from the front, both sides and behind
     node tools/pocket/kitsheet.js --only oak --seeds 4      the same prop, four lucks
     node tools/pocket/kitsheet.js --only stall --variants   and in every kind it comes in
     node tools/pocket/kitsheet.js --tag building --opt '{"lit":1}' --night
     node tools/pocket/kitsheet.js --check             the check, no browser needed
     node tools/pocket/kitsheet.js --builder           only the builder's own part of it
     node tools/pocket/kitsheet.js --list              names, sizes, parts, tags, options
     node tools/pocket/kitsheet.js --sizes             measure them all and write each
                                                       size into the source
     node tools/pocket/kitsheet.js --shapes            the kit's own meshes, by themselves

   Sheets go to --out DIR (kitsheets/ in the system's temporary folder);
   --tile, --cols and --rows lay them out, --yaw and --tilt turn the camera.
   Each prop stands beside an avatar 5.4 studs tall, on a stud floor, with
   its name, size and number of parts underneath.  It is drawn by PK.Gfx in
   headless Chromium from a static server at --port (8111), which can be
   python3 -m http.server 8111 at the top of the repository.

   The check builds every prop with several seeds, with every switch thrown
   and every kind it comes in, and with nonsense for options, and says what
   is wrong: something under the floor or over it, a size field that is not
   the size, a part that touches nothing, two faces of different colours in
   one plane (they flicker), a decal or a shape that does not exist, a part
   that does not follow when the prop is scaled and turned, a mover that does
   not start where it was built, more than sixty parts.  A prop's tags may
   excuse it: 'loose' has bits that float (rain, sparks), 'lopsided' is not
   centred, 'air' stands on nothing.  It ends by trying the builder itself:
   frames, luck, rows, nonsense, the stage. */
'use strict';
var fs = require('fs');
var os = require('os');
var path = require('path');

var ROOT = path.join(__dirname, '..', '..');
var KIT = ['kit.js', 'kit_places.js', 'kit_things.js'].filter(function (f) { return fs.existsSync(path.join(ROOT, 'static/js/pocket', f)); });

function arg(name, fallback) {
  var i = process.argv.indexOf('--' + name);
  if (i < 0) return fallback;
  var v = process.argv[i + 1];
  return v !== undefined && v.indexOf('--') !== 0 ? v : true;
}

/* the kit in Node: it only needs the shapes and the names of the paints */
function load() {
  global.window = global;
  ['engine/geometry.js', 'engine/shapes.js', 'engine/textures.js', 'engine/world_emblems.js', 'pocket/core.js']
    .concat(KIT.map(function (f) { return 'pocket/' + f; }))
    .forEach(function (f) { require(path.join(ROOT, 'static/js', f)); });
  return global.PK;
}

/* the kit's own meshes, each as a prop of its own, to look at */
function asProps() {
  var K = PK.Kit;
  Object.keys(K.shapes).forEach(function (n) {
    var s = K.shapes[n], k = 4 / Math.max(s[0], s[1], s[2]);
    K.prop(n, [s[0] * k, s[1] * k, s[2] * k], 'shape lopsided', {}, function (b) { b.up(n, 0, 0, 0, s[0] * k, s[1] * k, s[2] * k, '#e8a13c'); });
  });
  return Object.keys(K.shapes);
}

function chosen(K) {
  if (arg('shapes', false)) return asProps();
  var names = K.names(), only = arg('only', ''), tag = arg('tag', ''), file = arg('file', '');
  if (only && only !== true) {
    names = [];
    String(only).split(',').forEach(function (n) { if (K.props[n]) names.push(n); else console.error('no prop called ' + n); });
  }
  if (tag && tag !== true) { var of = K.find(tag); names = names.filter(function (n) { return of.indexOf(n) >= 0; }); }
  if (file && file !== true) {
    var src = fs.readFileSync(path.join(ROOT, 'static/js/pocket', String(file).replace(/(\.js)?$/, '.js')), 'utf8');
    names = names.filter(function (n) { return src.indexOf("('" + n + "', [") >= 0; });
  }
  var from = parseInt(arg('from', '0'), 10), to = parseInt(arg('to', '100000'), 10);
  return names.slice(from, to);
}

// ================================================================== the check
var V = {
  sub: function (a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; },
  add: function (a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; },
  mul: function (a, k) { return [a[0] * k, a[1] * k, a[2] * k]; },
  dot: function (a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; },
  cross: function (a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; },
  len: function (a) { return Math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]); }
};
var MESH = null;

/* a part's corners and triangles where they really are */
function shapeOf(p) {
  var X = PK.xf, r = p.r || [0, 0, 0], m = X.make(p.p[0], p.p[1], p.p[2], r[0], r[1], r[2], p.s[0], p.s[1], p.s[2]);
  var mesh = MESH[p.t], src = mesh.positions, pts = [], lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], i, j;
  for (i = 0; i < src.length; i += 3) {
    var q = X.point(m, src[i], src[i + 1], src[i + 2]);
    pts.push(q);
    for (j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], q[j]); hi[j] = Math.max(hi[j], q[j]); }
  }
  return { part: p, pts: pts, idx: mesh.indices, lo: lo, hi: hi, m: m };
}
function apart(a, b, slack) {
  for (var j = 0; j < 3; j++) if (a.lo[j] > b.hi[j] + slack || b.lo[j] > a.hi[j] + slack) return true;
  return false;
}

/* flat pieces: every triangle with its plane */
function facets(s) {
  if (s.facets) return s.facets;
  var out = [];
  for (var t = 0; t < s.idx.length; t += 3) {
    var a = s.pts[s.idx[t]], b = s.pts[s.idx[t + 1]], c = s.pts[s.idx[t + 2]], n = V.cross(V.sub(b, a), V.sub(c, a)), l = V.len(n);
    if (l < 0.012) continue;                       // smaller than anybody would see
    n = V.mul(n, 1 / l);
    var f = { n: n, d: V.dot(n, a), v: [a, b, c], lo: [], hi: [] };
    for (var j = 0; j < 3; j++) { f.lo.push(Math.min(a[j], b[j], c[j])); f.hi.push(Math.max(a[j], b[j], c[j])); }
    out.push(f);
  }
  return (s.facets = out);
}
/* the area two coplanar triangles share */
function shared(f, g) {
  var n = f.n, u = Math.abs(n[0]) < 0.8 ? V.cross(n, [1, 0, 0]) : V.cross(n, [0, 1, 0]);
  u = V.mul(u, 1 / V.len(u));
  var w = V.cross(n, u);
  function flat(p) { return [V.dot(p, u), V.dot(p, w)]; }
  var poly = f.v.map(flat), clip = g.v.map(flat);
  function area(q) {
    var a = 0; for (var i = 0; i < q.length; i++) { var k = (i + 1) % q.length; a += q[i][0] * q[k][1] - q[k][0] * q[i][1]; } return a / 2;
  }
  if (area(clip) < 0) clip.reverse();
  for (var i = 0; i < 3 && poly.length; i++) {
    var a = clip[i], b = clip[(i + 1) % 3], out = [];
    for (var k = 0; k < poly.length; k++) {
      var p = poly[k], q = poly[(k + 1) % poly.length];
      var dp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]), dq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]);
      if (dp >= 0) out.push(p);
      if ((dp >= 0) !== (dq >= 0)) { var z = dp / (dp - dq); out.push([p[0] + (q[0] - p[0]) * z, p[1] + (q[1] - p[1]) * z]); }
    }
    poly = out;
  }
  return poly.length < 3 ? { a: 0 } : { a: Math.abs(area(poly)), at: poly.reduce(function (s, v) {
    return [s[0] + v[0] / poly.length, s[1] + v[1] / poly.length];
  }, [0, 0]), u: u, w: w };
}
/* is a point inside a closed shape?  count the crossings of a ray */
function inside(s, p) {
  for (var j = 0; j < 3; j++) if (p[j] < s.lo[j] || p[j] > s.hi[j]) return false;
  var hits = 0, d = [0.5773, 0.5771, 0.5777];
  for (var t = 0; t < s.idx.length; t += 3) {
    var a = s.pts[s.idx[t]], e1 = V.sub(s.pts[s.idx[t + 1]], a), e2 = V.sub(s.pts[s.idx[t + 2]], a), h = V.cross(d, e2), k = V.dot(e1, h);
    if (Math.abs(k) < 1e-12) continue;
    var q = V.sub(p, a), u = V.dot(q, h) / k;
    if (u < 0 || u > 1) continue;
    var g = V.cross(q, e1), v = V.dot(d, g) / k;
    if (v < 0 || u + v > 1) continue;
    if (V.dot(e2, g) / k > 1e-9) hits++;
  }
  return hits % 2 === 1;
}
function look(p) { return [p.c, p.m || '', p.glow || 0, p.dec || '', p.st || 0, p.a === undefined ? 1 : p.a].join('|'); }
var GAP = 0.02;
function flicker(list) {
  var found = [];
  for (var i = 0; i < list.length; i++) for (var j = i + 1; j < list.length; j++) {
    var a = list[i], b = list[j];
    if (apart(a, b, GAP) || look(a.part) === look(b.part)) continue;
    var A = facets(a), Bf = facets(b), total = 0, at = null, n = null;
    for (var x = 0; x < A.length; x++) for (var y = 0; y < Bf.length; y++) {
      var f = A[x], g = Bf[y];
      if (V.dot(f.n, g.n) < 0.9995 || Math.abs(f.d - g.d) > GAP || apart(f, g, GAP)) continue;
      var s = shared(f, g);
      if (s.a < 0.004) continue;
      // buried in a third part, nobody ever sees it
      var pt = V.add(V.add(V.mul(s.u, s.at[0]), V.mul(s.w, s.at[1])), V.mul(f.n, Math.max(f.d, g.d) + 0.012));
      if (list.some(function (q, k) { return k !== i && k !== j && (q.part.a === undefined || q.part.a >= 0.999) && inside(q, pt); })) continue;
      if (f.n[1] < -0.98 && pt[1] < 0.05) continue;      // the underside of what stands on the floor
      total += s.a; at = at || pt; n = n || f.n;
    }
    if (total > 0.02) found.push({ a: i, b: j, area: total, at: at, n: n });
  }
  return found;
}

/* how far apart two sets of points' hulls are (GJK, the slow and sure way) */
function support(pts, d) {
  var best = -1e9, at = pts[0]; for (var i = 0; i < pts.length; i++) { var k = V.dot(pts[i], d); if (k > best) { best = k; at = pts[i]; } } return at;
}
function nearestOf(simplex) {
  var best = null;
  for (var mask = 1; mask < 1 << simplex.length; mask++) {
    var q = simplex.filter(function (_, i) { return mask >> i & 1; }), n = q.length, w;
    if (n === 1) w = [1];
    else {
      // the point of the plane through q nearest the origin, as weights
      var o = q[0], E = q.slice(1).map(function (p) { return V.sub(p, o); }), k = n - 1, M = [], i, j;
      for (i = 0; i < k; i++) { M.push([]); for (j = 0; j < k; j++) M[i].push(V.dot(E[i], E[j])); M[i].push(-V.dot(E[i], o)); }
      var bad = false;
      for (i = 0; i < k && !bad; i++) {
        var piv = i;
        for (j = i + 1; j < k; j++) if (Math.abs(M[j][i]) > Math.abs(M[piv][i])) piv = j;
        if (Math.abs(M[piv][i]) < 1e-12) { bad = true; break; }
        var tmp = M[i]; M[i] = M[piv]; M[piv] = tmp;
        for (j = 0; j < k; j++) if (j !== i) { var z = M[j][i] / M[i][i]; for (var c = i; c <= k; c++) M[j][c] -= z * M[i][c]; }
      }
      if (bad) continue;
      w = M.map(function (row, r) { return row[k] / row[r]; });
      w.unshift(1 - w.reduce(function (s, v) { return s + v; }, 0));
      if (w.some(function (v) { return v < -1e-9; })) continue;
    }
    var p = [0, 0, 0];
    q.forEach(function (v, i) { p = V.add(p, V.mul(v, w[i])); });
    if (!best || V.len(p) < best.l - 1e-12) best = { p: p, l: V.len(p), keep: q };
  }
  return best;
}
function between(A, B) {
  var d = V.sub(A[0], B[0]), simplex = [d], best = { p: d, l: V.len(d), keep: simplex };
  for (var it = 0; it < 40; it++) {
    if (best.l < 1e-6) return 0;
    var dir = V.mul(best.p, -1), s = V.sub(support(A, dir), support(B, V.mul(dir, -1)));
    if (V.dot(best.p, best.p) - V.dot(best.p, s) < 1e-7 * Math.max(1, best.l)) break;
    best = nearestOf(best.keep.concat([s])) || best;
    if (best.keep.length === 4) return 0;
  }
  return best.l;
}
/* shapes with holes and hooks are judged by their skin, triangle by triangle,
   not by their hull */
var HOLLOW = ('torus ring brim bowl arch hook horn cane spiral horseshoe tentacle crescent cowbrim tricorn petalcup spikecrown collar ' +
              'visor peak cape ruffle rainbowarc fan flag bowloop crackedshell ea_eggtop magnifier pk_arch pk_cup pk_banana pk_hull ' +
              'pk_drape pk_tieback pk_swag pk_sail pk_page pk_wave pk_ammonite pk_loop pk_hoop pk_dough pk_band pk_spoked ' +
              'pk_paperboat pk_dart pk_crane pk_tulip pk_shell pk_frill pk_crown pk_spring pk_strap').split(' ');
function triangleBoxes(s) {
  if (s.tris) return s.tris;
  var out = [];
  for (var t = 0; t < s.idx.length; t += 3) {
    var v = [s.pts[s.idx[t]], s.pts[s.idx[t + 1]], s.pts[s.idx[t + 2]]], f = { pts: v, lo: [], hi: [] };
    for (var j = 0; j < 3; j++) { f.lo.push(Math.min(v[0][j], v[1][j], v[2][j])); f.hi.push(Math.max(v[0][j], v[1][j], v[2][j])); }
    out.push(f);
  }
  return (s.tris = out);
}
function touches(a, b) {
  var slack = 0.06;
  if (apart(a, b, slack)) return false;
  var ha = HOLLOW.indexOf(a.part.t) >= 0, hb = HOLLOW.indexOf(b.part.t) >= 0;
  if (!ha && !hb) return between(a.pts, b.pts) <= slack;
  var hollow = ha ? a : b, other = ha ? b : a, both = ha && hb;
  return triangleBoxes(hollow).some(function (f) {
    if (apart(f, other, slack)) return false;
    if (!both) return between(f.pts, other.pts) <= slack;
    return triangleBoxes(other).some(function (g) { return !apart(f, g, slack) && between(f.pts, g.pts) <= slack; });
  });
}
/* the parts that nothing holds up: neither the floor nor each other */
function loose(list, stands, airy) {
  var n = list.length, seen = [], queue = [], i;
  if (airy) {
    var big = 0;
    list.forEach(function (s, k) { var v = s.part.s[0] * s.part.s[1] * s.part.s[2], w = list[big].part.s; if (v > w[0] * w[1] * w[2]) big = k; });
    seen[big] = 1; queue.push(big);
  }
  for (i = 0; i < n; i++) {
    var held = stands === 'floor' ? list[i].lo[1] < 0.07 : (stands === 'hang' ? list[i].hi[1] > -0.07 : false);
    if (held && !seen[i]) { seen[i] = 1; queue.push(i); }
  }
  if (!queue.length && n) { seen[0] = 1; queue.push(0); }
  while (queue.length) {
    var k = queue.pop();
    for (i = 0; i < n; i++) if (!seen[i] && touches(list[k], list[i])) { seen[i] = 1; queue.push(i); }
  }
  return list.map(function (_, j) { return j; }).filter(function (j) { return !seen[j]; });
}

/* A prop built in a frame -- twice the size, turned, tipped -- must be the
   same prop: every part where the frame puts it.  (What this catches is a
   part whose place or size was set by hand after it was made.) */
function framed(PK, name) {
  var X = PK.xf, a = PK.kit(5).put(name, 0, 0, 0, {}), b = PK.kit(5).put(name, 0, 0, 0, { k: 2, yaw: 0.9, rx: 0.3, rz: -0.2 }),
      F = X.make(0, 0, 0, 0.3, 0.9, -0.2), out = null;
  function mat(p, k) {
    var r = p.r || [0, 0, 0]; return X.make(p.p[0] * k, p.p[1] * k, p.p[2] * k, r[0], r[1], r[2], p.s[0] * k, p.s[1] * k, p.s[2] * k);
  }
  function off(m, n) { var d = 0; for (var i = 0; i < 12; i++) d = Math.max(d, Math.abs(m[i] - n[i])); return d; }
  if (a.parts.length !== b.parts.length) return 'is ' + a.parts.length + ' parts by itself and ' + b.parts.length + ' at twice the size';
  a.parts.forEach(function (p, i) {
    var d = off(X.mul(F, mat(p, 2)), mat(b.parts[i], 1));
    if (d > 0.01 && !out) out = 'part ' + i + ' (' + p.t + ' ' + p.c + ') is ' + d.toFixed(2) + ' out when the prop is scaled and turned';
  });
  a.marks.forEach(function (q, i) {
    var w = X.point(F, q.p[0] * 2, q.p[1] * 2, q.p[2] * 2), z = b.marks[i].p;
    if (V.len(V.sub(w, z)) > 0.01 && !out) out = 'the mark "' + q.name + '" is out when the prop is scaled and turned';
  });
  // and the movers, at rest, are exactly the parts they were lifted from
  if (a.movers.length && !out) {
    a.movers.forEach(function (v) { v.how = {}; });
    var groups = [], g = { group: function (parts) {
      var e = { parts: parts, at: function () {}, rot: [0, 0, 0], free: function () {} }; groups.push(e); return e;
    } };
    PK.Kit.stage(g, a);
    var left = a.parts.filter(function (p) { return p.mv !== undefined; });
    groups.slice(1).forEach(function (e, n) {
      var m = e.m, up = e.parent;
      while (up && up !== groups[0]) { m = X.mul(up.m, m); up = up.parent; }
      left.filter(function (p) {
        return p.mv === n;
      } ).forEach(function (p, i) {
        if (off(X.mul(m, mat(e.parts[i], 1)), mat(p, 1)) > 0.01 && !out) out = 'mover "' + a.movers[n].name + '" does not start where it was built';
      });
    });
  }
  return out;
}
/* every switch thrown and every kind tried, one at a time: what a map may ask
   for that the prop does not do by itself */
function variants(P) {
  var out = [];
  Object.keys(P.opts).forEach(function (k) {
    var d = P.opts[k], one;
    if (d && d.any) d.any.forEach(function (v) { if (!(typeof v === 'string' && v[0] === '#')) { one = {}; one[k] = v; out.push(one); } });
    else if (d === 0 || d === 1) { one = {}; one[k] = 1 - d; out.push(one); }
  });
  return out;
}
function triangles(parts) { return parts.reduce(function (n, p) { return n + (MESH[p.t] ? MESH[p.t].indices.length / 3 : 0); }, 0); }

function check(PK, names) {
  var K = PK.Kit, painters = {}, bad = 0, total = 0, heavy = [], dear = [], told = {}, sum = 0;
  MESH = global.Geometry.build();
  global.Textures.painters().forEach(function (n) { painters[n] = 1; });
  function say(name, what) { bad++; (told[name] = told[name] || []).push(what); }
  function num(v) { return typeof v === 'number' && isFinite(v); }
  function unfit(p) {                         // a part no renderer could draw
    return !p.p.every(num) || !p.s.every(function (v) { return num(v) && v > 0; }) || (p.r && !p.r.every(num)) ||
        !/^#[0-9a-f]{6}$/i.test(p.c) || !MESH[p.t] || (p.dec && !painters[p.dec] && p.dec.indexOf('t~') !== 0);
  }
  function figures(list, places) { return list.map(function (v) { return v.toFixed(places); }).join(','); }
  /* faces in one plane, and parts that touch nothing; ``seen`` is what has
     been said already */
  function judge(name, as, parts, seen) {
    var P = K.props[name], list = parts.map(shapeOf);
    function who(j) { return j + ' (' + parts[j].t + ' ' + parts[j].c + ')'; }
    flicker(list).forEach(function (f) {
      if (seen[f.a + '-' + f.b]) return;
      seen[f.a + '-' + f.b] = 1;
      say(name, as + 'parts ' + who(f.a) + ' and ' + who(f.b) + ' share a face, ' + f.area.toFixed(2) + ' at ' + figures(f.at, 2) + ' facing ' +
          figures(f.n, 1));
    });
    if (P.tags.indexOf('loose') < 0) loose(list, P.stands, P.tags.indexOf('air') >= 0).forEach(function (j) {
      if (seen[j]) return;
      seen[j] = 1;
      say(name, as + 'part ' + who(j) + ' at ' + figures(parts[j].p, 2) + ' touches nothing');
    });
  }
  var quick = !!arg('quick', false), warned = [], was = console.warn;
  console.warn = function (m) { warned.push(m); };
  names.forEach(function (name) {
    var P = K.props[name], most = [0, 0, 0], least = [1e9, 1e9, 1e9], seeds = quick ? 2 : 6, count = 0, seen = {};
    for (var seed = 1; seed <= seeds; seed++) {
      warned.length = 0;
      var b = PK.kit(seed).put(name, 0, 0, 0, {}), parts = b.parts;
      if (warned.length) say(name, warned.join('; '));
      if (!parts.length) { if (seed === 1) say(name, 'no parts'); continue; }
      count = Math.max(count, parts.length);
      var wrong = parts.filter(unfit);
      if (wrong.length) { say(name, 'a bad part: ' + JSON.stringify(wrong[0])); continue; }
      var M = K.measure(parts), i;
      for (i = 0; i < 3; i++) { most[i] = Math.max(most[i], M.size[i]); least[i] = Math.min(least[i], M.size[i]); }
      if (P.stands === 'floor' && M.lo[1] < -0.13)        // (a leaning post digs its heel in)
        say(name, 'seed ' + seed + ': ' + M.lo[1].toFixed(2) + ' under the floor');
      if (P.stands === 'floor' && M.lo[1] > 0.06) say(name, 'seed ' + seed + ': ' + M.lo[1].toFixed(2) + ' above the floor');
      if (P.stands === 'hang' && Math.abs(M.hi[1]) > 0.06) say(name, 'seed ' + seed + ': hung from ' + M.hi[1].toFixed(2));
      if (P.stands === 'deck' && M.lo[1] > 0) say(name, 'a deck with nothing under it');
      if (seed === 1 && P.tags.indexOf('lopsided') < 0) {
        var cx = (M.lo[0] + M.hi[0]) / 2, cz = (M.lo[2] + M.hi[2]) / 2;
        if (Math.abs(cx) > M.size[0] * 0.09 + 0.25 || Math.abs(cz) > M.size[2] * 0.11 + 0.3) say(name, 'off centre by ' + figures([cx, cz], 2));
      }
      if (seed <= (quick ? 1 : 3)) judge(name, 'seed ' + seed + ': ', parts, seen);
    }
    for (var a = 0; a < 3; a++) {
      if (most[a] > P.size[a] * 1.03 + 0.12) say(name, 'size[' + a + '] says ' + P.size[a] + ', is up to ' + most[a].toFixed(2));
      if (most[a] < P.size[a] * 0.93 - 0.12) say(name, 'size[' + a + '] says ' + P.size[a] + ', is at most ' + most[a].toFixed(2));
    }
    if (!quick) variants(P).forEach(function (o) {
      var as = 'with ' + JSON.stringify(o).slice(1, -1) + ': ';
      warned.length = 0;
      var parts = PK.kit(1).put(name, 0, 0, 0, o).parts;
      if (warned.length) say(name, as + warned.join('; '));
      if (!parts.length) { say(name, as + 'no parts'); return; }
      var M = K.measure(parts);
      if (parts.length > 60) say(name, as + parts.length + ' parts');
      if (P.stands === 'floor' && (M.lo[1] < -0.13 || M.lo[1] > 0.06)) say(name, as + 'stands at ' + M.lo[1].toFixed(2));
      if (P.stands === 'hang' && Math.abs(M.hi[1]) > 0.06) say(name, as + 'hung from ' + M.hi[1].toFixed(2));
      judge(name, as, parts, Object.create(seen));          // (what is wrong with every kind has been said)
    });
    var out = framed(PK, name), tris = triangles(K.parts(name));
    if (out) say(name, out);
    sum += tris;
    if (tris > 9000) dear.push(name + ' (' + Math.round(tris / 100) / 10 + 'k)');
    // nonsense in, a map still standing out
    var junk = { col: null, col2: 'purple-ish', n: -3, h: 'tall', w: NaN, d: 0, len: -8, lit: 'yes', text: 7, k: -2, yaw: 'left', seed: {}, cols: [],
        kind: 'nothing', open: 9, floors: 0 };
    warned.length = 0;
    try { PK.kit(3).put(name, NaN, undefined, 'x', junk); PK.kit().put(name); } catch (e) { say(name, 'threw on nonsense: ' + e); }
    if (count > 60) heavy.push(name + ' (' + count + ')');
    total += count;
  });
  console.warn = was;
  Object.keys(told).forEach(function (n) {
    console.log(n + ':'); told[n].slice(0, 12).forEach(function (t) { console.log('    ' + t); });
    if (told[n].length > 12) console.log('    ...and ' + (told[n].length - 12) + ' more');
  });
  if (heavy.length) { console.log('more than sixty parts: ' + heavy.join(', ')); bad += heavy.length; }
  if (dear.length) console.log('more than nine thousand triangles (worth knowing, not wrong): ' + dear.join(', '));
  console.log(names.length + ' props, ' + (total / names.length).toFixed(1) + ' parts and ' + Math.round(sum / names.length)
      + ' triangles each on average, ' + bad + ' things wrong');
  return bad;
}

/* What the builder promises, whatever it is building (--check of the whole
   kit runs this too): frames, luck, rows and rings, nonsense, the stage. */
function promises(PK) {
  var K = PK.Kit, bad = 0, b, p, n, was = console.warn, warned = 0;
  function ok(yes, what) { if (!yes) { bad++; console.log('the builder: ' + what); } }
  function same(a, c) { return JSON.stringify(a) === JSON.stringify(c); }
  function near(a, c, e) { return a.every(function (v, k) { return Math.abs(v - c[k]) < (e || 1e-6); }); }
  function far(q, x, z) { return Math.sqrt((q[0] - x) * (q[0] - x) + (q[2] - z) * (q[2] - z)); }

  b = PK.kit(3);
  ok(b.at(5, 1, 0, 1, 2) === b && b.put('bench', 0, 0, 0) === b && b.scatter({ n: 0 }) === b && b.row('bench', [0, 0, 0], [9, 0, 0]) === b &&
     b.round('bench', 0, 0, 4, 3) === b && b.push(0, 0, 0) === b && b.pop() === b && b.mark('x') === b, 'something does not chain');
  b = PK.kit(1); b.at(10, 0, 0, Math.PI / 2, 2); p = b.box(1, 0, 0, 1, 1, 1, '#ffffff');
  ok(near(p.p, [10, 1, -2]) && near(p.s, [2, 2, 2]), 'at() does not turn, move and size: ' + p.p);
  b.at(); b.push(0, 1, 0, 0.5, 0.3, 0.2).pop().pop().pop(); p = b.box(0, 0, 0, 1, 1, 1);
  ok(near(p.p, [0, 0.5, 0]) && !p.r, 'at() and pop() do not go home');
  b = PK.kit(1); b.at(2, 0, 3, 0.4); p = b.f; K.names().forEach(function (x) { b.put(x, 0, 0, 0); });
  ok(b.f === p && !b.stack.length && b.mv === -1 && b.who === '' && b.hue === null, 'put() leaves the frame disturbed');

  // luck: the same seed the same thing, and a neighbour changes nothing
  ok(same(PK.kit(9).put('townhouse', 1, 0, 2).scatter({ names: 'oak', n: 9 }).parts,
      PK.kit(9).put('townhouse', 1, 0, 2).scatter({ names: 'oak', n: 9 }).parts), 'the same seed built two different maps');
  p = PK.kit(9).put('flats', 1, 0, 2).parts;
  ok(same(p, PK.kit(9).put('oak', -30, 0, 0).put('flats', 1, 0, 2).parts.slice(-p.length)), 'a tree changed the flats');
  ok(!same(PK.kit(9).put('bookshelf', 0, 0, 0).parts, PK.kit(10).put('bookshelf', 0, 0, 0).parts), 'two seeds, one bookshelf');
  function shapes(o) { return PK.kit(2).put('stall', 0, 0, 0, o).parts.map(function (q) { return q.p; }); }
  ok(same(shapes({ col: '#112233' }), shapes({})), 'choosing a colour changed the shape');
  ok(PK.kit(1).put('car', 0, 0, 0, { col: '#112233' }).parts.some(function (q) {
    return q.tint === 1 && q.c === '#112233';
  }), 'the main colour is not marked for tint');

  // nonsense, and a prop that breaks
  console.warn = function () { warned++; };
  try {
    b = PK.kit().put('nothing at all').put(null).put(undefined, NaN, 'x', {}).put(['oak', 'nope'], 0, 0, 0, null).put([], 1, 1, 1);
    b.scatter().scatter(null).scatter({ names: [], n: 3 }).scatter({ names: {}, n: 3 }).scatter({ names: 'bush', n: -4 }).scatter({ names: 'bush',
        n: 4, area: { r: 0 } });
    b.scatter({ names: 'bush', n: 5, avoid: function () {
      return true;
    } }).row('bench', [0, 0, 0], [0, 0, 0]).row([], [0, 0, 0], [4, 0, 0]).round('bench', 0, 0, 0, 0).round([], 0, 0, 3, 2);
    b.stringLights([0, 5, 0], [0, 5, 0]).bunting([0, 5, 0], [6, 5, 0], { n: 2 }).rope([0, 0, 0], [0, 0, 0]).face(0, 0, 0, 1).wheel(0, 0, 0, 1,
        1).mover('m', 0, 0, 0, null, function () {
    });
    b.sign(undefined, 0, 0, 0, 0, 0, 0); K.find(); K.find('nope'); K.parts('nope'); K.measure([]); K.tags(); b.marked('smoke');
    n = PK.kit(1).put('oak', 0, 0, 0).parts.length;
    K.prop('broken for the check', [1, 1, 1], 'test', {}, function (q) { q.box(0, 0, 0, 1, 1, 1); q.push(3, 3, 3); throw new Error('no'); });
    ok(PK.kit(1).put('oak', 0, 0, 0).put('broken for the check', 5, 0, 0).put('oak', 9, 0, 0).parts.length === n * 2,
        'a broken prop cost more than itself');
    delete K.props['broken for the check'];
  } catch (e) { ok(false, 'threw on nonsense: ' + e.stack); }
  console.warn = was;
  ok(warned > 0 && warned < 14, 'unknown names were mentioned ' + warned + ' times');
  ok(K.sign('a~b', '#ffffff', '#000000', 2).split('~').length === 5, 'a ~ breaks a sign');

  // many of them: apart, in the ring, off the path; a row even, a ring round
  var at = [];
  PK.kit(4).scatter({ n: 60, area: { x: 3, z: -2, r: 30, r0: 8 }, gap: 1, k: 1, avoid: function (x) {
    return Math.abs(x) < 2;
  } , names: function (q) {
    at.push(q.point(0, 0, 0));
  } });
  ok(at.length > 40 && at.every(function (q) { var d = far(q, 3, -2); return d < 30.01 && d > 7.99 && Math.abs(q[0]) >= 2; }), 'scatter strayed');
  ok(at.every(function (q, j) { return at.every(function (r, k) { return j === k || far(q, r[0], r[2]) > 1.99; }); }), 'scatter crowded');
  at = PK.kit(1).row('bench', [0, 0, 0], [30, 0, 0], { n: 3 }).marked('seat');
  ok(near(at.map(function (q) { return q.p[0]; }), [5, 15, 25], 0.3), 'a row is uneven');
  function cars(o) { return PK.kit(1).row('car', [0, 0, 0], [40, 0, 0], o).parts; }
  ok(same(cars({ n: 3, col: '#112233', k: 0.5 }), cars({ n: 3, o: { col: '#112233', k: 0.5 } })), 'a row does not take its options either way');
  at = PK.kit(1).round('chair', 0, 0, 5, 4).marked('seat');
  ok(at.every(function (q) {
    return Math.abs(far(q.p, 0, 0) - 5) < 0.2 && Math.sin(q.yaw) * q.p[0] + Math.cos(q.yaw) * q.p[2] < 0;
  }), 'a ring is not round, or does not face in');

  // the stage: nothing lost, the wheel carries its cabins, and all of it goes
  var groups = [], g = { group: function (parts) {
    var e = { parts: parts, rot: [0, 0, 0], at: function () {}, free: function () { e.dead = 1; } }; groups.push(e); return e;
  } };
  function held() { return groups.reduce(function (t, e) { return t + e.parts.length; }, 0); }
  b = PK.kit(1).put('ferris', 0, 0, 0).put('windmill', 60, 0, 0); p = K.stage(g, b, { most: 3 });
  ok(p.movers.length === 3 && held() === b.parts.length, 'most: 3 lost a part');
  groups = []; p = K.stage(g, b); n = p.movers[0].group.m.slice(); p.update(0.5); p.update(NaN);
  ok(p.movers.length === b.movers.length && held() === b.parts.length && !near(n, p.movers[0].group.m) && p.movers[0].group.m.every(isFinite),
      'the stage does not turn');
  ok(p.movers.some(function (v) { return v.name === 'cabin' && v.group.parent === p.movers[0].group; }), 'the cabins came off the wheel');
  p.free(); ok(groups.every(function (e) { return e.dead; }), 'free() left something behind');
  return bad;
}

/* measure them, and write what they measure into the source */
function sizes(PK, names) {
  var K = PK.Kit, changed = 0;
  KIT.forEach(function (file) {
    var at = path.join(ROOT, 'static/js/pocket', file), src = fs.readFileSync(at, 'utf8'), was = src;
    names.forEach(function (name) {
      var key = "('" + name + "', [", i = src.indexOf(key);
      if (i < 0) return;
      var most = [0, 0, 0];
      for (var seed = 1; seed <= 6; seed++) K.measure(PK.kit(seed).put(name, 0, 0, 0, {}).parts).size.forEach(function (v, a) {
        most[a] = Math.max(most[a], v);
      });
      var end = src.indexOf(']', i), next = most.map(function (v) { return String(Math.round(v * 10) / 10); }).join(', ');
      if (src.slice(i + key.length, end) !== next) { src = src.slice(0, i + key.length) + next + src.slice(end); changed++; }
    });
    if (src !== was) fs.writeFileSync(at, src);
  });
  console.log(changed + ' sizes written');
}

function list(PK, names) {
  var K = PK.Kit;
  MESH = global.Geometry.build();
  names.forEach(function (n) {
    var P = K.props[n], opts = Object.keys(P.opts).map(function (k) {
      var v = P.opts[k];
      return k + ': ' + (v && v.any ? v.any.join('/') : (typeof v === 'string' ? v : JSON.stringify(v)));
    }).join(', ');
    var parts = K.parts(n);
    console.log(n + '  [' + P.size.join(' x ') + ']  ' + parts.length + ' parts, ' + triangles(parts) + ' triangles  <' + P.tags.join(' ') + '>'
        + (opts ? '  {' + opts + '}' : ''));
  });
}

// ================================================================= the sheets
async function sheets(names) {
  var pw = require('playwright');
  var out = arg('out', path.join(os.tmpdir(), 'kitsheets')), port = arg('port', '8111');
  fs.mkdirSync(out, { recursive: true });
  var browser = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
      '--ignore-gpu-blocklist'] });
  var page = await browser.newPage({ viewport: { width: 400, height: 400 } });
  page.on('console', function (m) {
    if ((m.type() === 'error' || m.type() === 'warning') && m.text().indexOf('GPU stall') < 0) console.error('[page] ' + m.text());
  });
  page.on('pageerror', function (e) { console.error('[page] ' + e.message); });
  await page.goto('http://127.0.0.1:' + port + '/tools/pocket/bench.html', { waitUntil: 'load' });
  for (var i = 0; i < KIT.length; i++) {
    if (!(await page.evaluate(function (f) {
      return !!document.querySelector('script[src$="/' + f + '"]');
    }, KIT[i]))) await page.addScriptTag({ url: '/static/js/pocket/' + KIT[i] });
  }
  if (arg('shapes', false)) await page.evaluate(asProps);
  var cols = parseInt(arg('cols', '5'), 10), rows = parseInt(arg('rows', '4'), 10), tile = parseInt(arg('tile', '300'), 10),
      turns = !!arg('turns', false), seeds = parseInt(arg('seeds', '1'), 10);
  var jobs = [], opt = JSON.parse(arg('opt', '{}')), seed = parseInt(arg('seed', '1'), 10), yaw = parseFloat(arg('yaw', '0.62'));
  names.forEach(function (n) {
    for (var s = 0; s < seeds; s++) (turns ? [0, HALF, Math.PI, -HALF] : [0]).forEach(function (t) {
      jobs.push({ name: n, seed: seed + s, yaw: (turns ? 0.35 : yaw) + t });
    });
    if (arg('variants', false)) variants(global.PK.Kit.props[n]).forEach(function (o) { jobs.push({ name: n, seed: seed, yaw: yaw, opt: o }); });
  });
  var made = [], per = cols * rows, start = parseInt(arg('first', '1'), 10);
  for (var at = 0; at < jobs.length; at += per) {
    var url = await page.evaluate(draw, { jobs: jobs.slice(at, at + per), cols: cols, tile: tile, opt: opt, night: !!arg('night', false),
        tilt: parseFloat(arg('tilt', '0.36')), alone: !!arg('alone', false), zoom: parseFloat(arg('zoom', '1')),
        live: parseFloat(arg('live', '-1')) });
    var file = path.join(out, (arg('name', 'sheet')) + '-' + ('0' + (start + at / per)).slice(-2) + '.png');
    fs.writeFileSync(file, Buffer.from(url.split(',')[1], 'base64'));
    made.push(file);
  }
  await browser.close();
  console.log(made.join('\n'));
}
var HALF = Math.PI / 2;

/* in the page: one sheet, as a data URL */
function draw(q) {
  var T = q.tile, LABEL = 30, SS = 2, K = PK.Kit, g = window.bench_g, man = window.bench_man, i;
  if (!g) {
    var c = document.createElement('canvas');
    c.style.cssText = 'position:fixed;left:0;top:0;width:' + T * SS + 'px;height:' + T * SS + 'px';
    document.body.appendChild(c);
    g = window.bench_g = new PK.Gfx(c, { keep: true });
    g.pixelRatio = 1; g.resize(T * SS, T * SS);
    man = window.bench_man = new PK.Puppet(PK.standIn(0), { seed: 1 });
    man.update(0.4);
  }
  var sheet = document.createElement('canvas'), rows = Math.ceil(q.jobs.length / q.cols), x = sheet.getContext('2d');
  sheet.width = q.cols * T; sheet.height = rows * (T + LABEL);
  x.fillStyle = '#20262e'; x.fillRect(0, 0, sheet.width, sheet.height);
  q.jobs.forEach(function (job, n) {
    var o = {}, b = PK.kit(job.seed), P = K.props[job.name];
    for (i in q.opt) o[i] = q.opt[i];
    for (i in job.opt) o[i] = job.opt[i];
    b.put(job.name, 0, 0, 0, o);
    var M = K.measure(b.parts), up = P.stands === 'hang' ? 0.8 - M.lo[1] : (P.stands === 'deck' ? -M.lo[1] : 0);
    g.groups.slice().forEach(function (e) { e.free(); });
    if (Textures.dropSigns) Textures.dropSigns();
    if (q.night) g.look({ sky: { top: '#141a3c', horizon: '#39406e', sun: [0.4, 0.7, 0.5], clouds: 0 }, sun: '#5a6498', ambient: '#4a5080',
        fog: { near: 1e5, far: 2e5 } });
    else g.look({ sky: { top: '#7fb2e0', horizon: '#dbe9f4', sun: [0.34, 0.7, 0.62], clouds: 0 }, fog: { near: 1e5, far: 2e5 }, ambient: '#b4bcc6' });
    var set = K.stage(g, b);
    if (q.live >= 0) set.update(q.live);
    set.at(0, up, 0);
    var size = M.size, cx = (M.lo[0] + M.hi[0]) / 2, cy = (M.lo[1] + M.hi[1]) / 2 + up, cz = (M.lo[2] + M.hi[2]) / 2;
    g.group([{ t: 'box', p: [cx, -0.5, cz], s: [900, 1, 900], c: q.night ? '#4a5a76' : '#b9c7d2' }]);
    var rad = Math.max(0.55, Math.sqrt(size[0] * size[0] + size[1] * size[1] + size[2] * size[2]) / 2) / q.zoom;
    var fov = 26, dist = rad * 0.98 / Math.sin(fov * Math.PI / 360), a = job.yaw, t = q.tilt;
    g.cam.fov = fov; g.cam.near = Math.max(0.2, dist - rad * 4); g.cam.far = dist + rad * 14 + 40;
    g.cam.eye = [cx + Math.sin(a) * Math.cos(t) * dist, cy + Math.sin(t) * dist, cz + Math.cos(a) * Math.cos(t) * dist];
    g.cam.target = [cx, cy, cz];
    g.shadow.size = Math.max(3, rad * 1.7); g.shadow.center = [cx, cy, cz];
    g.beginFrame(0);
    if (!q.alone) {
      // to one side of the thing, whichever way it is being looked at
      var gap = Math.abs(Math.cos(a)) * size[0] / 2 + Math.abs(Math.sin(a)) * size[2] / 2 + 1.75, s = -1;
      man.pos = [cx + Math.cos(a) * gap * s, 0, cz - Math.sin(a) * gap * s]; man.yaw = a; man.draw(g);
    }
    g.render();
    var px = (n % q.cols) * T, py = Math.floor(n / q.cols) * (T + LABEL);
    x.imageSmoothingQuality = 'high';
    x.drawImage(g.canvas, 0, 0, g.canvas.width, g.canvas.height, px + 1, py + 1, T - 2, T - 2);
    // its name and options; its size, its parts, and anything else to know
    var line = job.name + (job.opt ? '  ' + JSON.stringify(job.opt).slice(1, -1).replace(/"/g, '') : '');
    x.save(); x.beginPath(); x.rect(px, py, T - 2, T + LABEL); x.clip();
    x.fillStyle = '#ffffff'; x.font = 'bold 13px Verdana'; x.fillText(line, px + 6, py + T + 13);
    line = size.map(function (v) { return v.toFixed(1); }).join(' x ') + '   ' + b.parts.length + ' parts';
    if (P.stands !== 'floor') line += '   ' + P.stands;
    if (b.movers.length) line += '   moves';
    x.fillStyle = '#a9b6c4'; x.font = '11px Verdana'; x.fillText(line, px + 6, py + T + 26);
    x.restore();
  });
  return sheet.toDataURL('image/png');
}

(async function main() {
  var PK = load(), names = chosen(PK.Kit);
  if (!names.length) { console.error('nothing to look at'); process.exit(1); }
  if (arg('sizes', false)) { sizes(PK, names); return; }
  if (arg('list', false)) { list(PK, names); return; }
  if (arg('builder', false)) {
    var broken = promises(PK); console.log(broken ? broken + ' things wrong' : 'the builder keeps its promises'); process.exit(broken ? 1 : 0);
  }
  if (arg('check', false)) process.exit(check(PK, names) + (names.length === PK.Kit.names().length ? promises(PK) : 0) ? 1 : 0);
  await sheets(names);
})().catch(function (e) { console.error(e); process.exit(1); });
