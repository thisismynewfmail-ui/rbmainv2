/* LOUD! -- the chart maker: which notes of the tune come down the road, on
   which drum, for a small drum (0, LOUD), a big one (1) and an enormous one (2).

   Nobody places notes by hand.  The strongest notes of each bar are taken
   first, drums are poured into the holes on the harder two, a BOOM lands on
   every fourth bar of the chorus, and then the hands are dealt: up the scale
   is the right thumb, down is the left, quick pairs are always both, and no
   thumb is ever asked to go faster than THUMB says.  The same song always
   makes the same chart, on every phone.

     var C = L.chart(song, diff, rule)
     C.notes    in order: {step, kind: 'tap' | 'hold' | 'boom', side, pad 0..3
                (on LOUD 0 and 3), len (steps, for a hold), k (its phrase), sec
                (its section's letter), w, p, fill, rep, slam}
     C.phrases  twenty of {k, step, end, sec, zone}
     C.solo {step, end}   C.end (the step of the last chord)   C.rests

   ``rule`` is a street's own say in it, all of it optional:
     bars: {H: function (at) {}}   a section with no tune writes its own bars;
                at has {step, bar, n, k, per, q, diff, add(note)}
     keep(note, diff)      false leaves a note of the tune out
     hold(note, diff)      false makes a long note a plain tap
     side(note)            0 or 1 insists on a thumb
     outer(note)           true insists on the outside drum
     speed: bpm            the fastest it will ever be played: thumbs are kept
                           to their limit at that speed
     rests: [1, 2, ...]    beats of silence at each z in the song's form
     two: true             a second, thin chart as well: its notes have tier 0,
                           the full one's have tier 1, and ahead(k) picks       */
(function (global) {
  'use strict';
  var PK = global.PK, L = PK.LOUD = PK.LOUD || {};

  var MINW = [2, 1, 0];                    // the weakest beat the tune is kept on
  var GAP = [0.45, 0.24, 0.12];            // how close two notes of it may be (seconds)
  var POUR = [[], ['S'], ['S', 'K', 'H']]; // drums poured into the holes
  var ROOM = [9, 0.30, 0.165];             // the room one of those needs either side
  var MOST = [1.75, 3.1, 5.4];             // notes a second, over a bar
  var LONG = [1.0, 0.75, 0.75];            // a note this long is held
  var SAME = [2, 3, 3];                    // times running for one hand
  var WAIT = [2.2, 1.4, 0.9];              // nobody stands about longer than this
  var CLEAR = [0.5, 0.3, 0.22];            // air round a BOOM
  L.THUMB = [0.45, 0.28, 0.20];            // the fastest one thumb is ever asked to go
  /* which phrases are which part of the way down */
  var ZONES = [0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 4, 4, 4, 4, 4, 4];

  L.chart = function (S, diff, rule) {
    rule = rule || {};
    var full = make(S, diff, rule, false);
    if (rule.two) {
      var thin = make(S, diff, rule, true);
      full.notes.forEach(function (n) { n.tier = 1; });
      thin.notes.forEach(function (n) { n.tier = 0; });
      // the last chord, and what the song itself owns, is in both: keep one of each
      full.notes = full.notes.concat(thin.notes.filter(function (n) { return n.k < 20; }));
      full.notes.sort(function (a, b) { return a.step - b.step || a.tier - b.tier; });
      full.notes.forEach(function (n) { if (n.k >= 20) delete n.tier; });
    }
    return full;
  };

  /* the nearest whole number; from half way, the even one */
  function nearest(v) { var f = Math.floor(v), r = v - f; return Math.abs(r - 0.5) < 1e-6 ? f + (f % 2) : Math.round(v); }

  function make(S, diff, rule, thin) {
    var per = S.per, sec1 = rule.speed ? 60 / (rule.speed * S.m.mul) / S.m.div : S.stepSec, q = sec1 * S.m.q, bar1 = sec1 * per;
    var pulse = q * (S.meter === '6/8' || S.meter === '12/8' ? 1.5 : 1), zi = 0, wait = 0, k = -1;
    var notes = [], phrases = [], rests = [];
    function weight(x) { return L.weight(S.meter, Math.round(x)); }
    function hits(kind, row) {
      var g = (S.drums[kind] || {})[row], out = [];
      for (var i = 0; g && i < g.length; i++) if (g[i] === 'x' || g[i] === 'X') out.push(i);
      return out;
    }
    function clear(list, x, sec) {
      for (var i = 0; i < list.length; i++) if (Math.abs(list[i].x - x) * sec1 < sec - 1e-6) return false;
      return true;
    }

    S.secs.forEach(function (sec) {
      var kind = sec.kind, own = rule.bars && rule.bars[kind], step, b;
      if (kind === 'in' || kind === 'solo') return;
      if (kind === 'end') { notes.push({ step: sec.step, t: sec.step * sec1 + wait, kind: 'boom', side: 2, pad: 4, k: 20, sec: 'end', w: 4, d: 0, p: null, last: true }); return; }
      for (b = 0; b < sec.n; b++) {
        step = sec.step + b * per;
        if (b % S.phrase === 0) { k++; phrases.push({ k: k, step: step, end: step + S.phrase * per, sec: kind, zone: ZONES[k] }); }
        var put = function (n) {
          n.k = n.k === undefined ? k : n.k; n.sec = kind; n.bar = b;
          n.d = n.d || 0; n.p = n.p === undefined ? null : n.p; n.t = n.step * sec1 + wait;
          notes.push(n);
          return n;
        };
        var src = kind, sb = b;
        if (!S.tune[kind] || own) {
          var at = { step: step, bar: b, n: sec.n, k: k, per: per, q: S.m.q, diff: diff, sec1: sec1, song: S, add: put, tune: null };
          if (own) { if (own(at) !== 'tune') continue; src = at.tune ? at.tune[0] : 'A'; sb = at.tune ? at.tune[1] : 0; }
          else { S.m.pulses.forEach(function (x, i) { put({ step: step + x, kind: 'tap', side: i % 2, w: 2 }); }); continue; }
        }
        // the tune's own notes, strongest first, then longest, then soonest
        var list = S.tune[src][sb % S.tune[src].length].map(function (e) { return { x: e.x, d: e.d * sec1, p: e.p, w: weight(e.x), sec: kind, bar: b, k: k }; });
        list = list.filter(function (o) { return (o.w >= MINW[diff] || o.d >= 0.75) && !(thin && o.w < 3 - diff) && !(rule.keep && rule.keep(o, diff) === false); });
        list.sort(function (a, c) { return c.w - a.w || c.d - a.d || a.x - c.x; });
        var got = [];
        list.forEach(function (o) { if (got.length < MOST[diff] * bar1 + 0.5 && clear(got, o.x, GAP[diff])) got.push(o); });
        // drums into the holes; the first verse goes easy
        if (!thin) {
          var first = sec.i === 1, rows = first && diff === 1 ? [] : first && diff === 2 ? ['S'] : POUR[diff];
          rows.forEach(function (row) {
            var list2 = hits(src, row).map(function (x) { return { x: x, w: weight(x) }; }).sort(function (a, c) { return c.w - a.w || a.x - c.x; });
            list2.forEach(function (o) {
              if (o.w === 0 && (row === 'H' || diff === 1)) return;
              if (got.length < MOST[diff] * bar1 && clear(got, o.x, ROOM[diff])) got.push({ x: o.x, d: 0, p: null, w: o.w, fill: true });
            });
          });
        }
        got.forEach(function (o) { put({ step: step + o.x, d: o.d, p: o.p, w: o.w, kind: 'raw', fill: !!o.fill }); });
        if (kind === 'B' && b % (diff === 2 && sec === S.last ? 2 : 4) === 0) put({ step: step, w: 4, kind: 'boom', side: 2, pad: 4 });
      }
      step = sec.step + sec.n * per;
      if (sec.mark === 'x') {
        var beat = S.m.div, last = notes.filter(function (n) { return n.step >= step - beat - 1e-6 && n.kind === 'raw'; });
        if (!last.length) last = [{ step: step - beat, w: 2, p: 0, d: 0, k: k, sec: kind, bar: sec.n - 1 }];
        for (var r = 1; r <= 4; r++) last.forEach(function (m) {
          notes.push({ step: m.step + r * beat, t: (m.step + r * beat) * sec1 + wait, kind: 'raw', w: m.w, p: m.p, d: 0, k: m.k, sec: m.sec, bar: m.bar, fill: m.fill, rep: r });
        });
        phrases[k].end += per;
      }
      if (sec.mark === 'z') {
        var n = rule.rests ? rule.rests[zi % rule.rests.length] : 0;
        zi++;
        if (n) { rests.push({ step: step, beats: n, k: k }); wait += n * q; }
        notes.push({ step: step, t: step * sec1 + wait, kind: 'boom', side: 2, pad: 4, w: 4, p: null, d: 0, k: k, sec: kind, bar: sec.n - 1, slam: true });
      }
    });
    notes.sort(function (a, b) { return a.t - b.t || (a.kind === 'boom' ? 0 : 1) - (b.kind === 'boom' ? 0 : 1); });

    // one BOOM at a time, with air round it
    var out = [], booms = [];
    notes.forEach(function (n) {
      var l = out[out.length - 1];
      if (n.kind === 'boom' && l && l.kind === 'boom' && n.t - l.t < 1e-6) { if (n.slam) l.slam = true; return; }
      out.push(n);
    });
    out.forEach(function (n) { if (n.kind === 'boom') booms.push(n.t); });
    notes = out.filter(function (n) { return n.kind === 'boom' || booms.every(function (b) { return Math.abs(n.t - b) >= CLEAR[diff]; }); });

    // nobody waits about
    var held = Math.max(LONG[diff], 2 * pulse - 1e-6);
    out = [];
    notes.forEach(function (n) {
      var l = out[out.length - 1];
      if (l && !thin && S.tune[n.sec] && n.k - l.k <= 1 && !n.slam) {
        var busy = l.d >= held ? l.d : 0;
        if (n.t - l.t - busy > WAIT[diff] + 0.01) {
          var a = phrases[0].step * sec1, mid = nearest(((n.t + l.t + busy) / 2 - a) / pulse) * pulse + a;
          if (mid - l.t - busy > GAP[diff] && n.t - mid > GAP[diff]) out.push({ step: n.step - (n.t - mid) / sec1, t: mid, kind: 'raw', w: 2, p: null, d: 0, k: n.k, sec: n.sec, bar: n.bar, fill: true });
        }
      }
      out.push(n);
    });
    notes = out;

    // whose hand
    var res = [], side = 1, was = null, pt = -9, run = 0, lastT = [-9, -9], until = [-9, -9], THUMB = L.THUMB[diff];
    notes.forEach(function (n) {
      var s;
      if (n.kind === 'boom') {
        res.push(n);
        run = 0; pt = n.t; lastT = [pt, pt]; until = [-9, -9];
        res.forEach(function (m) { if (m.kind === 'hold' && m.t + m.dur > pt - 0.25) m.dur = Math.max(0.3, pt - 0.25 - m.t); });      // a BOOM wants both thumbs
        return;
      }
      var gap = n.t - pt, forced = rule.side && n.kind === 'raw' ? rule.side(n) : undefined;
      function free(z) { return n.t >= until[z] - 1e-6 && n.t - lastT[z] >= THUMB - 1e-6; }
      if (n.kind === 'tap') s = n.side;
      else {
        if (n.fill || n.p === null) s = 1 - side;
        else if (was === null) s = 0;
        else if (n.p === was && gap > 0.3 + 1e-6) s = side;
        else if (n.p > was) s = 1;
        else if (n.p < was) s = 0;
        else s = 1 - side;
        if (s === side && (gap < 0.3 + 1e-6 || run >= SAME[diff])) s = 1 - side;
        if (forced === 0 || forced === 1) s = forced;
        if (!free(s)) {
          if (free(1 - s) && (diff > 0 || n.t >= until[s] - 1e-6)) s = 1 - s;
          else return;
        }
        n.kind = n.d >= held && !(rule.hold && rule.hold(n, diff) === false) ? 'hold' : 'tap';
        n.dur = n.kind === 'hold' ? Math.max(0.3, n.d - 0.5 * pulse) : 0;
        if (n.p !== null) was = n.p;
      }
      run = s === side ? run + 1 : 1;
      n.side = s; side = s; pt = n.t; lastT[s] = n.t;
      until[s] = n.kind === 'hold' ? n.t + n.dur + 0.10 : -9;
      if (diff === 0 && n.kind === 'hold') until = [until[s], until[s]];
      n.outside = n.w >= 3 || n.d >= 0.75 || !!(rule.outer && rule.outer(n));
      res.push(n);
    });

    // both houses of a phrase always get something
    phrases.forEach(function (P) {
      var mine = res.filter(function (n) { return n.k === P.k && n.kind !== 'boom'; }), taps = mine.filter(function (n) { return n.kind === 'tap'; });
      [0, 1].forEach(function (z) {
        if (taps.length >= 2 && !mine.some(function (n) { return n.side === z; })) taps[Math.floor(taps.length / 2)].side = z;
      });
    });
    res.forEach(function (n) {
      if (n.kind !== 'boom') n.pad = diff === 0 ? (n.side ? 3 : 0) : n.outside ? (n.side ? 3 : 0) : (n.side ? 2 : 1);
      n.len = n.dur ? n.dur / sec1 : 0;
    });
    return { notes: res, phrases: phrases, rests: rests, solo: { step: S.solo.step, end: S.solo.step + S.solo.n * per }, end: S.end.step, diff: diff };
  }
})(typeof window !== 'undefined' ? window : globalThis);
