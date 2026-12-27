/* CONGA! -- brains: the rivals', and the autopilot that shows a party off
   behind the title, proves it can be won and says what a score is worth.

   The autopilot plays at five levels of skill (CG.SKILLS), from a first go to
   somebody who has been here all summer.  In the game it moves a pretend thumb
   (P.thumb), so that it tries out the controls too; in the tests it turns the
   line itself.  A party tells it the one thing it could not guess with

     think: function (P, L, bot) {...}      returns true if it has steered

   using what is handed out here: CG.head(P, L, x, z) which way that is,
   CG.go(P, L, heading) steer there without running into anybody,
   CG.orbit(P, L, centre, r, what, more) go round something until it is taken,
   CG.reaches(L, r) is the line long enough for a ring of that size,
   CG.free(P, L) has it nothing better to do. */
(function (global) {
  'use strict';
  var PK = global.PK, CG = PK.Conga, T = CG.T, PI = Math.PI, TAU = PI * 2;
  var sin = Math.sin, cos = Math.cos, sqrt = Math.sqrt, abs = Math.abs, atan2 = Math.atan2, max = Math.max, min = Math.min, floor = Math.floor;
  var wrap = CG.wrap;
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }

  /* every: how often it thinks (beats).  wobble: how far off its thumb is.
     rings: how often it notices one.  bank: how long a line it likes to cash
     in.  care: how often it looks where it is going; ahead: how far.  wait:
     how long it will hold on for a chorus. */
  CG.SKILLS = {
    beginner: { every: 0.70, wobble: 0.45, rings: 0, bank: 9, care: 0.35, ahead: 1.2, see: 26, wait: 0, inChorus: 0.75 },
    clumsy: { every: 0.45, wobble: 0.28, rings: 0.15, bank: 12, care: 0.6, ahead: 1.5, see: 30, wait: 0, inChorus: 1 },
    careful: { every: 0.30, wobble: 0.14, rings: 0.6, bank: 22, care: 0.85, ahead: 2.0, see: 40, wait: 6, inChorus: 0.75 },
    good: { every: 0.22, wobble: 0.08, rings: 1, bank: 32, care: 0.95, ahead: 2.3, see: 46, wait: 14, inChorus: 0.7, hey: 1 },
    expert: { every: 0.16, wobble: 0.03, rings: 1, bank: 46, care: 1, ahead: 2.6, see: 52, wait: 26, inChorus: 0.72, love: 1.35, hey: 1, late: 14 }
  };

  // --------------------------------------------------------------- the feeler
  /* how many beats until something solid, turning from here towards h */
  function clear(P, L, h, beats, pad) {
    var x = L.x, z = L.z, a = L.h, sp = T.speed * L.pace, st = 1 / 6, t = 0, i, k, o, dx, dz, lim = T.turn * L.nimble * st, map = P.map, lines = P.lines;
    while (t < beats) {
      a += clamp(wrap(h - a), -lim, lim);
      x += sin(a) * sp * st; z += cos(a) * sp * st; t += st;
      if (!P.wrapped && !P.inside(x, z)) return t + 0.6;            // walls only slide you
      if (map.danger && map.danger(P, x, z, t, L)) return t;
      for (i = 0; i < lines.length; i++) {
        o = lines[i];
        if (o === L || o.show) continue;
        var solid = o.solid();
        dx = P.dx(o.x - x); dz = P.dz(o.z - z);
        if (abs(dx) > solid + 6 || abs(dz) > solid + 6) continue;
        var ux = P.dx(o.x + sin(o.h) * t * 5 - x), uz = P.dz(o.z + cos(o.h) * t * 5 - z);
        if (ux * ux + uz * uz < pad * pad) return t;
        // the line will have moved up by then
        for (k = 0; k <= solid; k += 2.5) {
          o.point(max(0, k - t * sp), spare);
          dx = P.dx(spare[0] - x); dz = P.dz(spare[1] - z);
          if (dx * dx + dz * dz < pad * pad) return t;
        }
      }
    }
    return 99;
  }
  var spare = [0, 0], TRY = [0, 0.35, -0.35, 0.7, -0.7, 1.05, -1.05, 1.5, -1.5, 2.1, -2.1, 2.8];
  function safe(P, L, h, beats, pad) {
    var best = h, most = -1;
    for (var i = 0; i < TRY.length; i++) {
      var t = clear(P, L, h + TRY[i], beats, pad);
      if (t >= 99) return h + TRY[i];
      if (t > most) { most = t; best = h + TRY[i]; }
    }
    return best;
  }
  CG.safe = safe;
  CG.head = function (P, L, x, z) { return atan2(P.dx(x - L.x), P.dz(z - L.z)); };
  function steer(P, L, h) {
    if (L.player && P.thumb) P.thumb(h); else L.want = L.h + wrap(h - L.h);
    L.bot.goal = h;
  }
  /* go that way, with this brain's wobble and care */
  CG.go = function (P, L, h, raw) {
    var b = L.bot, k = b.skill || b;
    if (!raw) h += (P.r() - 0.5) * 2 * (k.wobble || 0.05);
    if (P.r() < (k.care === undefined ? 1 : k.care)) h = safe(P, L, h, k.ahead || 1.7, 2.6);
    steer(P, L, h);
    return true;
  };
  CG.free = function (P, L) { return !L.bot.job && !(L.bot.sulk > P.beat); };
  CG.reaches = function (L, r) { return L.len() > TAU * r * 1.08 + 4; };

  // ------------------------------------------------------------ going round
  /* Go round c ({x, z}) at r until it is taken, gone, or has gone on too
     long.  what: 'ring', 'trick' or 'bank'.  more.track: fn() -> {x, z} for a
     middle that moves; more.stop: fn() -> true to give it up. */
  CG.orbit = function (P, L, c, r, what, more) {
    var cr = sin(L.h) * P.dz(c.z - L.z) - cos(L.h) * P.dx(c.x - L.x), j, k;
    j = { c: { x: c.x, z: c.z }, r: r, dir: cr > 0 ? 1 : -1, what: what, until: P.beat + P.dist(L.x, L.z, c.x, c.z) / 5 + TAU * r / 6 * 1.7 + 3,
          rings: P.stats.rings + P.stats.crashes, tricks: P.stats.trick };
    for (k in more) j[k] = more[k];
    L.bot.job = j;
    return j;
  };
  function round(P, L, c, r, dir) {
    var dx = P.dx(L.x - c.x), dz = P.dz(L.z - c.z), d = sqrt(dx * dx + dz * dz) || 1e-3, th = atan2(dx, dz), a;
    if (d > r + 7) a = th + dir * Math.acos(clamp(r / d, -1, 1)); else a = th + dir * clamp(4.2 / r, 0.25, 1);
    return atan2(P.dx(c.x + sin(a) * r - L.x), P.dz(c.z + cos(a) * r - L.z));
  }
  CG.round = round;
  function finished(P, L) {
    var b = L.bot, j = b.job;
    if (!j) return;
    if (P.beat > j.until) { if (j.what !== 'bank') b.sulk = P.beat + 8; b.job = null; return; }
    if (j.what === 'ring' && P.stats.rings + P.stats.crashes !== j.rings) { b.job = null; return; }
    if (j.what === 'trick' && P.stats.trick !== j.tricks) { b.job = null; return; }
    if (j.stop && j.stop()) { b.job = null; return; }
    if (j.track) { var c = j.track(); if (!c) { b.job = null; return; } j.c = c; }
    if (j.what === 'bank' && (!P.open(j.floor) || L.slots() < P.need(j.floor))) b.job = null;
  }

  CG.think = function (P, L, dt) {
    var b = L.bot;
    if (!b || L.show) return;
    b.t = (b.t || 0) - dt;
    if (b.t > 0) return;
    if (b.rival) {
      b.t = 0.25;
      if (P.map.thinkRival && P.map.thinkRival(P, L, b)) return;
      rival(P, L, b);
      return;
    }
    b.t = b.skill.every;
    finished(P, L);
    if (P.map.think && P.map.think(P, L, b)) return;
    CG.play(P, L, b);
  };
  /* hand the line over to the autopilot */
  CG.autopilot = function (P, skill) {
    var k = typeof skill === 'string' ? CG.SKILLS[skill] : skill;
    P.me.bot = { skill: k || CG.SKILLS.good };
    return P.me.bot;
  };

  // ------------------------------------------------------------ the autopilot
  var RADII = [3.5, 5.5, 7.5], cnt = [0, 0, 0], sx = [0, 0, 0], sz = [0, 0, 0];
  CG.play = function (P, L, b) {
    var k = b.skill, n = L.slots(), map = P.map, r = P.r, want, i, j, g, d;
    if (!b.job || b.job.what !== 'bank') {
      // is it time to cash in?
      var two = P.chorus(), left = P.end - P.beat, soon = P.toChorus(), goal = k.bank;
      if (two) goal = max(8, floor(k.bank * k.inChorus));
      if (soon < k.wait) goal = 999;
      if (left < 26) goal = 6;
      var cl = P.chorusLeft();
      if (cl > 9 && cl < 18) goal = min(goal, k.late || 10);
      if (n >= goal) {
        var bf = null, bd = 1e9;
        for (i = 0; i < P.floors.length; i++) {
          var f = P.floors[i];
          if (!P.open(f) || P.need(f) > n || (map.canBank && !map.canBank(P, f, L))) continue;
          d = P.dist(L.x, L.z, f.x, f.z) + TAU * f.r * 0.5;
          if (d < bd) { bd = d; bf = f; }
        }
        if (bf) CG.orbit(P, L, bf, bf.r + 2, 'bank', { floor: bf });
      }
    }
    if (!b.job) want = choose(P, L, b, k, map, r);
    if (b.job) want = round(P, L, b.job.c, b.job.r, b.job.dir);
    CG.go(P, L, want);
    if (k.hey && P.beat >= L.heyAt && b.job && b.job.what === 'bank' && P.dist(L.x, L.z, b.job.c.x, b.job.c.z) > b.job.r + 12 && abs(P.beat - Math.round(P.beat)) < 0.12) {
      if (P.shout) P.shout(); else P.hey(L);
    }
    void j; void g;
  };
  /* the best person to run at, or the best ring to draw, for the beats they cost */
  function choose(P, L, b, k, map, r) {
    var G = P.guests, best = 0, run = null, ring = null, i, q, m, g, h, dx, dz, d, u, turn, val, len = L.len(), near = [], love = k.love || 1.15;
    for (i = 0; i < G.length; i++) {
      g = G[i];
      if (g.by === 'none' || g.dizzy > 1) continue;
      dx = P.dx(g.x - L.x); dz = P.dz(g.z - L.z);
      d = sqrt(dx * dx + dz * dz);
      if (d > k.see + 8) continue;
      g.bd = d;
      near.push(g);
    }
    for (i = 0; i < near.length; i++) {
      g = near[i]; d = g.bd;
      if (d > k.see || g.solid || g.herd || (map.sees && !map.sees(P, L, g))) continue;
      turn = abs(wrap(atan2(P.dx(g.x - L.x), P.dz(g.z - L.z)) - L.h)) / T.turn * 0.55;
      if (g.by === 'any' && (!map.canRun || map.canRun(P, L, g))) {
        val = (g.kept ? g.v : g.base || 1) + (g.lost ? 0.5 : 0);
        if (b.show && P.dist(g.x, g.z, b.show[0], b.show[1]) < 40) val *= 1.4;
        if (map.likes) val *= map.likes(P, L, g);
        u = val * 1.9 / (d / 6 + turn + 1.1);
        if (u > best) { best = u; run = g; ring = null; }
      }
      if (!k.rings || r() > k.rings) continue;
      cnt[0] = cnt[1] = cnt[2] = sx[0] = sx[1] = sx[2] = sz[0] = sz[1] = sz[2] = 0;
      for (q = 0; q < near.length; q++) {
        h = near[q]; dx = P.dx(h.x - g.x); if (dx > 7.5 || dx < -7.5) continue;
        dz = P.dz(h.z - g.z); if (dz > 7.5 || dz < -7.5 || h.solid) continue;
        d = dx * dx + dz * dz;
        for (m = 0; m < 3; m++) if (d < RADII[m] * RADII[m]) { cnt[m]++; sx[m] += dx; sz[m] += dz; }
      }
      for (m = 0; m < 3; m++) {
        if (cnt[m] < 3 && !(g.by === 'ring' && cnt[m] >= 2) && !g.base) continue;
        var cx = g.x + sx[m] / cnt[m], cz = g.z + sz[m] / cnt[m], ro = 0, sum = 0, set = [];
        for (q = 0; q < near.length; q++) {
          h = near[q]; dx = P.dx(h.x - g.x); dz = P.dz(h.z - g.z);
          if (h.solid || dx * dx + dz * dz >= RADII[m] * RADII[m]) continue;
          dx = P.dx(h.x - cx); dz = P.dz(h.z - cz);
          ro = max(ro, dx * dx + dz * dz); sum += h.kept ? h.v : h.base || 2; set.push(h);
        }
        var R = max(3.4, sqrt(ro) + 2.7);
        if (R > 10.5 || TAU * R * 1.05 + 3 > len || !around(P, L, cx, cz, R)) continue;
        if (b.show && P.dist(cx, cz, b.show[0], b.show[1]) < 40) sum *= 1.4;
        if (map.likesRing) sum *= map.likesRing(P, L, { x: cx, z: cz, r: R, n: set.length, list: set });
        d = P.dist(cx, cz, L.x, L.z);
        u = sum * 1.9 / (max(0, d - R) / 6 + TAU * R / 6 * 1.05 + turn + 0.8) * love;
        if (u > best) { best = u; ring = { x: cx, z: cz, r: R }; run = null; }
      }
    }
    if (ring) { CG.orbit(P, L, ring, ring.r, 'ring'); return L.h; }
    if (run) return CG.head(P, L, run.x, run.z);
    if (!b.way || P.dist(b.way[0], b.way[1], L.x, L.z) < 8 || P.beat > b.wayT) { b.way = P.spot(12); b.wayT = P.beat + 14; }
    return CG.head(P, L, b.way[0], b.way[1]);
  }
  /* is there room to go all the way round? */
  function around(P, L, x, z, R) {
    var i, o, d;
    if (!P.wrapped && !(P.inside(x + R, z) && P.inside(x - R, z) && P.inside(x, z + R) && P.inside(x, z - R))) return false;
    for (i = 0; i < P.blocks.length; i++) { o = P.blocks[i]; if (o.off) continue; d = P.dist(o.x, o.z, x, z); if (d > R - o.r - 1.3 && d < R + o.r + 1.3) return false; }
    for (i = 0; i < P.lines.length; i++) { o = P.lines[i]; if (o !== L && !o.show && P.dist(o.x, o.z, x, z) < R + 4) return false; }
    return true;
  }
  CG.around = around;

  // --------------------------------------------------------------- the rivals
  /* The Drifter takes whoever is near, the Grabber is after the circle you are
     after (and, later on, the loose end of your line), the Show-off cuts across
     in front of you and is always off to a dance floor.  And now and then any
     of them waves at somebody, and does not look where it is going. */
  function rival(P, L, b) {
    var n = L.slots(), me = P.me, r = P.r, map = P.map, want, i, f, g, d, u, rv = map.rivals || {};
    if (b.dreamT === undefined || P.beat > b.dreamT) {
      var odds = P.beat < 64 ? 0.16 : (P.beat < 192 ? 0.12 : 0.09);
      b.dream = r() < odds; b.dreamT = P.beat + (b.dream ? 2 : 1);
      if (b.dream) P.tell('dream', { line: L });
    }
    if (b.job && (P.beat > b.job.until || !P.open(b.job.floor) || P.need(b.job.floor) > n)) b.job = null;
    if (b.bankAt === undefined) b.bankAt = (L.kind === 'showoff' ? 9 : 12) + floor(r() * 7);
    if (!b.job && n >= min(b.bankAt, L.cap)) {
      var open = P.floors.filter(function (q) { return P.open(q) && P.need(q) <= n && (!map.canBank || map.canBank(P, q, L)); });
      if (open.length) { f = open[floor(r() * open.length)]; CG.orbit(P, L, f, f.r + 2, 'bank', { floor: f }); b.bankAt = undefined; }
    }
    if (b.job) want = round(P, L, b.job.c, b.job.r, b.job.dir);
    else {
      var best = 0, hit = null, steal = null, v = P.view;
      if (rv.steal && L.kind === 'grabber' && me.members.length >= 6 && P.beat > me.cutAt + 10 && n < L.cap) {
        // a tail is only fair game while it is on your screen
        me.point(me.end() - 4, spare);
        if (abs(P.dx(spare[0] - v.x)) < v.w && P.dz(spare[1] - v.z) < v.up && P.dz(spare[1] - v.z) > -v.down && P.dist(spare[0], spare[1], L.x, L.z) < 26) steal = [spare[0], spare[1]];
      }
      if (steal && r() < 0.8) want = CG.head(P, L, steal[0], steal[1]);
      else {
        if (n < L.cap) for (i = 0; i < P.guests.length; i++) {
          g = P.guests[i];
          if (g.by !== 'any' || g.dizzy > 0 || (map.canRun && !map.canRun(P, L, g))) continue;
          d = P.dist(g.x, g.z, L.x, L.z);
          if (d > 40) continue;
          u = (g.lost ? 1.5 : 1) / (d / 6 + abs(wrap(CG.head(P, L, g.x, g.z) - L.h)) * 0.5 + 1);
          if (L.kind === 'grabber') { if (P.dist(g.x, g.z, me.x + sin(me.h) * 12, me.z + cos(me.h) * 12) < 12) u *= 1.5; }
          else if (L.kind === 'drifter' && P.dist(g.x, g.z, me.x, me.z) < 12) u *= 0.4;
          if (u > best) { best = u; hit = g; }
        }
        if (L.kind === 'showoff' && P.dist(me.x, me.z, L.x, L.z) < 30 && (b.strut === undefined || P.beat > b.strut)) {
          b.strut = P.beat + 14 + r() * 8; b.strutTo = P.beat + 3; b.side = r() < 0.5 ? 1 : -1;
        }
        if (b.strutTo > P.beat) want = CG.head(P, L, me.x + sin(me.h) * 13 + cos(me.h) * 8 * b.side, me.z + cos(me.h) * 13 - sin(me.h) * 8 * b.side);
        else if (hit) want = CG.head(P, L, hit.x, hit.z);
        else {
          if (!b.way || P.dist(b.way[0], b.way[1], L.x, L.z) < 8 || P.beat > b.wayT) { b.way = P.spot(10); b.wayT = P.beat + 16; }
          want = CG.head(P, L, b.way[0], b.way[1]);
        }
      }
    }
    if (!b.dream) want = safe(P, L, want, 1.7, 2.6);
    // never turn on somebody who cannot see it coming
    steer(P, L, want);
  }
})(typeof window !== 'undefined' ? window : globalThis);
