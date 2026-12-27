/* PAGE TURNER -- what lies on the road: the phrases, the solver that proves
   there is a way through them, and the dealer that lays them out in time
   with the tune.

   A row is written  left mid right / left mid right : the first telling, then
   the second.  .  nothing   L  jump it   B  slide under it   W  go round, or
   flip   G  a hole   R  a ramp   T  a long thing with a road on top.  A book
   may have letters of its own (see ``cells`` in the guide).

   The solver is a dozen lines and three things use it: the dealer (how many
   moves does the next row take, and so how much time should it get; where do
   the dots go), the autopilot, and the tests.  A state is a lane, a telling
   and whether you are up on a table: never more than twenty-four of them.  */
(function () {
  'use strict';
  var PK = window.PK, PT = PK.PT = PK.PT || {};

  // tier, name, rows
  var WRITTEN = [
    '1|Good morning|W../..W ..W/W.. .W./.W.',
    '1|Skipping|LLL/.L. .../... L.L/LLL',
    '1|Mind your head|BBB/B.B .../... .B./BBB',
    '1|The door|WWW/... .../... .../WWW',
    '1|Peekaboo|WWW/... LLL/LLL .../WWW',
    '1|Side step|WW./.WW .../... .WW/WW.',
    '1|Over and under|LLL/BBB .../... BBB/LLL',
    '1|Kerb|LWL/.WL .../... .WL/LW.',
    '1|First ramp|RW./.WR T../..T .../...',
    '2|Two doors|WWW/WW. .../... .WW/WWW',
    '2|Chequers|.W./W.W W.W/.W. .W./W.W',
    '2|Hop or flip|LLL/WWW WWW/LLL .../...',
    '2|Duck or flip|BBB/WWW WWW/BBB .../...',
    '2|Potholes|GW./.WG .WG/GW. GW./.WG',
    '2|Corner shop|WWL/BWW .../... BWW/WWL',
    '2|Gate and step|.WW/WWW L.L/LLL WWW/WW.',
    '2|Up we go|WRW/R.W .TW/T.L WTL/TWW .../...',
    '2|Crossing|W../WW. .WW/WW. ..W/.WW',
    '2|Gap year|GGG/WWW .../... WWW/GGG',
    '3|Zipper|W.W/WWW WWW/W.W W.W/WWW WWW/W.W',
    '3|Side zip|.WW/WWW WWW/.WW .WW/WWW WWW/.WW',
    '3|Diagonal|WW./WWW WWW/W.W .WW/WWW',
    '3|Washing line|BWW/WWB WWB/BWW BWW/WWB',
    '3|Puddles|GWW/WWW WWW/GW. G.W/WWG',
    '3|High road|RWW/WWR TWG/GWT TWL/LWT .../...',
    '3|Picket line|LWW/WWL WWW/LW. LWL/WWW',
    '3|Low ceiling|B.W/WWW WWW/W.B BWW/WWB',
    '3|Market day|W.L/BW. .WW/WWB LW./.WW',
    '3|Slalom|.WW/WWW W.W/WW. WWW/W.W',
    '3|Tunnel|BWB/WWW WWW/BWB BBB/WWW',
    '3|Tall and short|RW./WLW TLW/.W. TWL/W.W WWW/...',
    '4|Quick zip|WW./WWW WWW/WW. WW./WWW WWW/WW. WW./WWW',
    '4|Cross-stitch|WW./WWW WWW/.WW WW./WWW',
    '4|Needle|WLW/WWW WWW/BWW LWW/WWW',
    '4|Pinball|.WW/WWB WWW/W.W BWW/WW. WWW/.WW',
    '4|Tightrope|RWW/WWW TWW/WWW TWW/WWW WWW/WLW',
    '4|Hurdles|LWL/WWW WWW/LWL WLW/WWW WWW/LLL',
    '4|Swiss cheese|GWG/WWW WWW/GWW WGG/WWW',
    '4|Trapdoor|RWW/WWW TWW/WWT WWW/WWT WWW/.WW',
    '4|Revolving door|WWW/.WW W.W/WWW WWW/WW. .WW/WWW',
    '5|Big zip|W.W/WWW WWW/W.W WW./WWW WWW/WW. W.W/WWW WWW/W.W',
    '5|Eye of a needle|WWL/WWW WWW/WBW LWW/WWW',
    '5|Switchback|.WW/WWW WWW/WW. .WW/WWW WWW/WW.',
    '5|Sewing machine|WLW/WWW WWW/WLW BWW/WWW WWW/BWW',
    '5|Roof jump|RWW/WWW TWW/WWW WWW/TWW WWW/WLW',
    '5|Storm|WWB/LWW LWW/WWB WBW/WWW WWW/WLW',
    '5|Typhoon|WWG/WWW WWW/BWW GWW/WWW WWW/WWL',
    '6|The works|WLW/WWW WWW/WWB BWW/WWW WWW/WLW WWL/WWW',
    '6|Marathon zip|W.W/WWW WWW/W.W W.W/WWW WWW/WW. WW./WWW WWW/W.W .WW/WWW WWW/.WW',
    '6|Threadbare|LWW/WWW WWW/WW. BWW/WWW WWW/WWL .WW/WWW'
  ];

  // the six chapters, and what they ask (the Sequel takes over from the last)
  PT.PAGE = 50;
  PT.PAGES = [12, 14, 16, 18, 19, 21];
  PT.SEQUEL = 22;
  var FAST = [21, 24, 26.5, 29, 31.5, 33.5], RISE = 1.5;
  var TIERS = [[1, 1, 1, 2], [1, 2, 2, 2], [2, 3, 3, 3], [3, 3, 4, 4], [3, 4, 5, 5], [4, 4, 5, 5]], LAST = [4, 5, 5, 6];
  var PERMOVE = [0.75, 0.60, 0.50, 0.43, 0.38, 0.34], LEAST = [1.25, 1.00, 0.88, 0.78, 0.72, 0.66];
  PT.EASE = { 1: 1.10, 2: 1.05, 3: 1, 4: 0.955, 5: 0.915 };
  PT.pagesOf = function (ch) { return ch < 6 ? PT.PAGES[ch] : PT.SEQUEL; };
  PT.speedAt = function (ch, k) { return ch < 6 ? FAST[ch] + RISE * k : Math.min(38, 35 + 0.8 * (ch - 6) + 0.8 * k); };
  PT.perMove = function (ch) { return ch < 6 ? PERMOVE[ch] : Math.max(0.24, 0.31 - 0.02 * (ch - 6)); };
  PT.leastGap = function (ch) { return ch < 6 ? LEAST[ch] : 0.66; };

  // ================================================================ the solver
  var JUMP = PT.JUMP = 1, SLIDE = PT.SLIDE = 2, HIGH = 4, NO = PT.NO = -1;

  /* What a cell asks of somebody who arrives in it: NO, or 0 with JUMP or
     SLIDE and HIGH (up on a table afterwards) added */
  function asks(c, high) {
    switch (c) {
      case '.': return 0;
      case 'L': case 'G': return JUMP;
      case 'B': return SLIDE;
      case 'R': return HIGH;
      case 'T': return high ? HIGH : NO;
      default: return NO;
    }
  }
  /* the same for a row of a run's own: a book's letters and rows have their say */
  function met(R, row, side, lane, high) {
    if (row.ask) { var a = row.ask(lane, side, high); if (a !== undefined) return a; }
    var c = row.cells[side].charAt(lane), own = R && R.book.codes[c];
    if (own) return typeof own.ask === 'function' ? own.ask(lane, side, row, high) : (own.ask === undefined ? NO : own.ask);
    return asks(c, high);
  }
  PT.met = met;
  function apart(a, b, n, round) { var d = Math.abs(a - b); return round ? Math.min(d, n - d) : d; }
  PT.apart = apart;

  /* The cheapest way through rows from a set of starting states.
       from   a state, or {state: cost}
       o      lanes, round (the road has no edges), R, flip (what a flip
              costs: 1), bonus(i, lane, side, act) taken off a state's cost
     A state is lane * 4 + side * 2 + high.  -> {cost, steps: [{lane, side,
     high, act, moves, flip}]} (one a row), or null when there is no way */
  function solve(rows, from, o) {
    o = o || {};
    var n = o.lanes || 3, S = n * 4, flip = o.flip === undefined ? 1 : o.flip, i, s, q, back = [], now = {}, k;
    if (typeof from === 'number') now[from] = 0; else for (k in from) now[k] = from[k];
    for (i = 0; i < rows.length; i++) {
      var next = {}, trail = {}, any = false;
      for (q = 0; q < S; q += 2) {
        var lane = q >> 2, side = (q >> 1) & 1;
        for (var high = 0; high < 2; high++) {
          var a = met(o.R, rows[i], side, lane, !!high);
          if (a === NO) continue;
          var to = lane * 4 + side * 2 + (a & HIGH ? 1 : 0), act = a & 3, own = act ? 1 : 0;
          if (rows[i].fee) own += rows[i].fee(lane, side) || 0;
          if (o.bonus) own -= o.bonus(i, lane, side, act) || 0;
          for (k in now) {
            s = +k;
            if ((s & 1) !== high) continue;
            var d = apart(s >> 2, lane, n, o.round), f = ((s >> 1) & 1) !== side, c = now[k] + d * (o.lane || 1) + (f ? flip : 0) + own;
            if (next[to] === undefined || c < next[to] - 1e-9) {
              next[to] = c; any = true;
              trail[to] = { from: s, lane: lane, side: side, high: !!(a & HIGH), act: act, moves: d + (f ? 1 : 0) + (act ? 1 : 0), flip: f };
            }
          }
        }
      }
      if (!any) return i ? finish(i, back, now) : null;
      back.push(trail); now = next;
    }
    return finish(rows.length, back, now);
  }
  function finish(n, back, now) {
    var best = null, k, steps = [];
    for (k in now) if (best === null || now[k] < now[best]) best = k;
    var cost = now[best], at = +best;
    for (var i = n - 1; i >= 0; i--) { var t = back[i][at]; steps.unshift(t); at = t.from; }
    return { cost: cost, steps: steps, ends: now, whole: n === back.length };
  }
  PT.solve = solve;

  // =============================================================== the phrases
  function text(row) { return { cells: [row[0], row[1]] }; }
  function never(rows) {
    // can it be got through, from somewhere, without a single flip?
    for (var side = 0; side < 2; side++) {
      var lanes = [0, 1, 2], high = [false, false, false], ok = true;
      for (var i = 0; i < rows.length && ok; i++) {
        var next = [], h = [false, false, false], seen = {};
        for (var l = 0; l < 3; l++) {
          for (var q = 0; q < lanes.length; q++) {
            var a = asks(rows[i][side].charAt(l), high[lanes[q]]);
            if (a !== NO) { if (!seen[l]) { seen[l] = 1; next.push(l); } h[l] = h[l] || !!(a & HIGH); }
          }
        }
        lanes = next; high = h; ok = lanes.length > 0;
      }
      if (ok) return false;
    }
    return true;
  }
  PT.PHRASES = WRITTEN.map(function (line) {
    var f = line.split('|'), rows = f[2].split(' ').map(function (r) { return r.split('/'); });
    return { tier: +f[0], name: f[1], rows: rows, shut: never(rows) };
  });
  function back(s) { return s.split('').reverse().join(''); }
  /* the same phrase seen in a mirror, or with its two tellings swapped */
  PT.turned = function (rows, mirror, swap) {
    return rows.map(function (r) {
      var a = mirror ? back(r[0]) : r[0], b = mirror ? back(r[1]) : r[1];
      return swap ? [b, a] : [a, b];
    });
  };

  // ================================================================ the dealer
  /* Lays rows out ahead of the runner.  Everything it decides comes from its
     own dice and from how far it has got, never from what the player does, so
     an edition is the same road for everybody who is dealt it.

       D.ch, D.page()       the chapter being laid (0..) and the page
       D.z, D.beat          where, and on which beat of the course, the last
                            thing laid will be reached
       D.v                  how fast the runner will be going there
       D.at                 {lane, side}: the cheapest way through, so far
       D.pick(tier)         a phrase's rows, as the core would choose them
       D.lay(spec)          one row: {cells: ['W.W', 'WWW'], beats or gap (sec;
                            left alone the solver decides), kind, data, ...}
       D.skip(sec)          empty road                                        */
  PT.dealer = function (R, seed) {
    var book = R.book, rng = PK.rng(seed), n = book.lanes, round = book.round;
    var beat = 60 / book.bpm, half = 30 / book.bpm, ease = (PT.EASE[R.ctx.map.difficulty] || 1) * (book.ease || 1);
    var D = {
      rng: rng, z: 0, beat: 0, ch: 0, from: 0, v: PT.speedAt(0, 0), at: { lane: (n - 1) >> 1, side: 0, high: false },
      dry: 1, count: 0, last: [], queue: [], letterAt: 2.2, dots: 0, marks: 0, turned: false, sinceBig: 0
    };
    var reach = {};                     // every state worth being in, and what it cost
    reach[D.at.lane * 4] = 0;

    D.page = function () { return D.z / PT.PAGE; };
    D.end = function () { return D.from + PT.pagesOf(D.ch) * PT.PAGE; };       // where this chapter stops
    D.part = function () { return PK.clamp01((D.z - D.from) / (PT.pagesOf(D.ch) * PT.PAGE)); };
    D.sec = function () { return D.beat * beat; };
    D.tier = function () {
      var list = D.ch < 6 ? TIERS[D.ch] : LAST, t = rng.pick(list);
      if (D.count % 5 === 0) t = D.ch < 3 ? 1 : 2;                             // every fifth phrase is a breather
      return PK.clamp(t + (book.tier || 0), 1, 6);
    };
    D.pick = function (tier) {
      var most = book.dry === undefined ? 2 : book.dry;
      function some(fn) {
        var l = PT.PHRASES.filter(function (p) { return fn(p) && (book.tables !== false || !/[RT]/.test(p.rows.join())); });
        var fresh = l.filter(function (p) { return D.last.indexOf(p.name) < 0; });
        return fresh.length ? fresh : l;
      }
      var l = some(function (p) { return p.tier === tier; });
      if (D.dry >= most) {                                                    // time for one that only a flip will open
        l = some(function (p) { return p.tier === tier && p.shut; });
        if (!l.length || l.length === 1 && D.last.indexOf(l[0].name) >= 0) l = some(function (p) { return p.tier === Math.max(2, tier) && p.shut; });
      }
      var p = rng.pick(l);
      D.last.push(p.name); if (D.last.length > 4) D.last.shift();
      D.dry = p.shut ? 0 : D.dry + 1;
      D.name = p.name;
      return PT.turned(p.rows, rng.chance(0.5), rng.chance(0.5));
    };

    /* how long the way to this row should take: time is bought by the move */
    function bought(row) {
      var worst = 0, least = Infinity, k, one = {};
      for (k in reach) least = Math.min(least, reach[k]);
      for (k in reach) {
        if (reach[k] > least + 0.01) continue;                                // somebody a good reader would never be
        one = solve([row], +k, { lanes: n, round: round, R: R });
        if (one) worst = Math.max(worst, one.steps[0].moves);
      }
      return worst;
    }
    function step(row) {
      var got = solve([row], reach, { lanes: n, round: round, R: R }), k, least = Infinity;
      if (!got) {                                                              // knocked off a table: the world gives way
        var low = {};
        for (k in reach) low[k & ~1] = Math.min(low[k & ~1] === undefined ? Infinity : low[k & ~1], reach[k]);
        got = solve([row], low, { lanes: n, round: round, R: R });
        if (!got) return null;
      }
      for (k in got.ends) least = Math.min(least, got.ends[k]);
      reach = {};
      for (k in got.ends) if (got.ends[k] <= least + 1.01) reach[k] = got.ends[k] - least;
      return got.steps[0];
    }
    D.states = function () { return reach; };

    /* move on by so many half-beats: where that is, and on which beat */
    function on(halves) {
      var sec = halves * half;
      D.v = PT.speedAt(D.ch, D.part()) * (book.pace || 1);
      D.z += D.v * sec; D.beat += halves / 2;
      R.anchor(D.beat, D.z);
      D.letterAt -= sec; D.sinceBig += sec;
    }
    D.on = on;
    D.halves = function (sec) {
      var h = Math.max(1, Math.round(sec / half));
      if (h * half < 0.64) h++;
      return h;
    };
    D.skip = function (sec) { on(Math.max(1, Math.round(sec / half))); };

    D.lay = function (spec) {
      var row = R.row(spec), was = { lane: D.at.lane, side: D.at.side, high: D.at.high }, moves = bought(row), halves, z0 = D.z;
      if (spec.beats) halves = Math.round(spec.beats * 2);
      else {
        var gap = spec.gap || Math.min(2.2, Math.max(PT.leastGap(D.ch), 0.42 + PT.perMove(D.ch) * moves) * ease * (spec.slack || 1));
        if (R.twist.gap) gap = R.twist.gap(gap, row, D) || gap;
        halves = D.halves(gap);
      }
      // a table is as long as the way to the row it began at, so it must know
      on(halves);
      row.z = D.z; row.beat = D.beat; row.gap = halves * half; row.v = D.v; row.ch = D.ch; row.moves = moves; row.phrase = D.name; row.z0 = z0;
      var way = step(row);
      if (way) { D.at = { lane: way.lane, side: way.side, high: way.high, act: way.act }; }
      row.way = { lane: D.at.lane, side: D.at.side, act: way ? way.act : 0, from: was, moves: moves };
      R.deal(row);
      if (R.twist.laid) R.twist.laid(row, was, D);
      D.count_ = (D.count_ || 0) + 1;
      return row;
    };

    /* enough to fill the view: one phrase, or whatever the book wants next */
    D.more = function () {
      var end = D.end(), list, i;
      if (D.z > end - 74) { D.turn(); return; }
      if (D.queue.length) { D.lay(D.queue.shift()); return; }
      list = R.twist.deal ? R.twist.deal(D) : null;
      if (!list) {
        D.count++;
        list = D.pick(D.tier());
        if (R.twist.rows) list = R.twist.rows(list, D) || list;
      }
      for (i = 0; i < list.length; i++) D.queue.push(list[i].cells ? list[i] : text(list[i]));
    };
    /* the end of a chapter: clear road while the page swings over */
    D.turn = function () {
      var at = D.z, z1;
      D.queue.length = 0;
      on(1);
      R.turnAt({ z: D.z, beat: D.beat, from: D.ch, to: D.ch + 1 });
      D.from = D.end();
      D.ch++;
      // three seconds and a little of nothing, at the new chapter's pace
      z1 = Math.max(D.from + 6, D.z + PT.speedAt(D.ch, 0) * 3);
      on(Math.max(2, Math.round((z1 - D.z) / (PT.speedAt(D.ch, 0) * (book.pace || 1)) / half)));
      D.last.length = 0; D.count = 0; D.dry = 1;
      var low = {}; low[D.at.lane * 4 + D.at.side * 2] = 0; reach = low;
      D.gapFrom = at;
      if (R.twist.chapter) R.twist.chapter(D.ch, D);
    };
    return D;
  };
})();
