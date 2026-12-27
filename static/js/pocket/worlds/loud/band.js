/* LOUD! -- the band: a street's shorthand (loud/songs.js) read, turned into a
   song PK.Sound can play, and played on a clock the whole game can trust.

   Everything on the street is placed by the STEP the song has reached (a step
   is a sixteenth; an eighth in 12/8), and a tempo map turns steps into
   seconds and back.  So a song may speed up, stand still for three beats or
   start again from the middle, and the road, the crowd, the thumbs and the
   sound all do it together, because none of them keeps a time of its own.

     L.readSong(id)          the shorthand as a model: meter, sections, bars
     L.bandSong(model)       the PK.Sound song made of it
     new L.Tempo(sec)        .time(step) .step(time) .rest(step, sec) .speed(step, sec)
     new L.Band(model, own)  .play(step, lead) .now() .retime(step) .loud(level) ... */
(function (global) {
  'use strict';
  var PK = global.PK, L = PK.LOUD = PK.LOUD || {};

  var MAJOR = [0, 2, 4, 5, 7, 9, 11], LEN = { w: 4, h: 2, q: 1, e: 0.5, s: 0.25 };
  var SCALES = { major: MAJOR, minor: [0, 2, 3, 5, 7, 8, 10], dorian: [0, 2, 3, 5, 7, 9, 10], mixolydian: [0, 2, 4, 5, 7, 9, 10], hijaz: [0, 1, 4, 5, 7, 8, 10] };
  var KEYS = { C: 0, 'C#': 1, D: 2, Eb: 3, E: 4, F: 5, G: 7, A: 9, Bb: 10, B: 11 };
  var ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII'];

  /* beats and div are the engine's (a jig is 2 and 6), q the steps in a quarter
     note, mul what turns our bpm into the engine's, and pulses the steps a
     foot comes down on: in seven, two short ones and a long one */
  L.METERS = {
    '4/4': { beats: 4, div: 4, q: 4, mul: 1, pulses: [0, 4, 8, 12] },
    '3/4': { beats: 3, div: 4, q: 4, mul: 1, pulses: [0, 4, 8] },
    '6/8': { beats: 2, div: 6, q: 4, mul: 1, pulses: [0, 6] },
    '12/8': { beats: 4, div: 3, q: 2, mul: 1, pulses: [0, 3, 6, 9] },
    '7/8': { beats: 7, div: 2, q: 4, mul: 2, pulses: [0, 4, 8] }
  };
  /* how much a step of the bar matters: 4 the first, 0 a sixteenth between */
  L.weight = function (meter, step) {
    if (step === 0) return 4;
    if (meter === '4/4') return step === 8 ? 3 : step % 4 === 0 ? 2 : step % 2 === 0 ? 1 : 0;
    if (meter === '3/4') return step % 4 === 0 ? 2 : step % 2 === 0 ? 1 : 0;
    if (meter === '6/8') return step === 6 ? 3 : step % 2 === 0 ? 1 : 0;
    if (meter === '12/8') return step === 6 ? 3 : step % 3 === 0 ? 2 : 1;
    return step === 8 ? 3 : step === 4 ? 2 : step % 2 === 0 ? 1 : 0;
  };

  // ------------------------------------------------------------ the reading
  function cut(line) { return line.trim().replace(/^\||\|$/g, '').split('|').map(function (x) { return x.trim(); }); }
  function semis(word) {
    var m = /^([b#]?)(\d)([',]*)$/.exec(word), s = MAJOR[+m[2] - 1] + (m[1] === 'b' ? -1 : m[1] === '#' ? 1 : 0);
    for (var i = 0; i < m[3].length; i++) s += m[3][i] === '\'' ? 12 : -12;
    return s;
  }
  /* '3e 1e -q' -> [{x: steps from the bar line, d: steps long, p: semitones}] */
  function notesOf(bar, q) {
    var t = 0, out = [];
    bar.split(/\s+/).forEach(function (word) {
      var m = /^(-|[b#]?\d[',]*)([whqes])(\.?)$/.exec(word), d = LEN[m[2]] * (m[3] ? 1.5 : 1) * q;
      if (m[1] !== '-') out.push({ x: t, d: d, p: semis(m[1]), w: m[1] });
      t += d;
    });
    return out;
  }

  var read = {};
  L.readSong = function (id) {
    if (read[id]) return read[id];
    var S = { id: id, chords: {}, lead: {}, bass: {}, drums: {} };
    (L.SONGS[id] || L.SONGS.one_to_seven).forEach(function (line) {
      var word = line.split(' ')[0], rest = line.slice(word.length + 1), f;
      if (word === 'title') S.title = rest;
      else if (word === 'key') {
        f = cut(rest);
        S.key = f[0].split(' ')[0]; S.scale = f[0].split(' ')[1]; S.bpm = +f[1].split(' ')[1]; S.meter = f[2];
        S.swing = +f[3].split(' ')[1]; S.phrase = +f[4].split(' ')[1]; S.lift = +f[5].split(' ')[1];
      } else if (word === 'form') S.form = rest.split(' ');
      else if (word === 'band') { f = cut(rest); S.players = f[0].split(' '); S.strums = f[1]; S.kit = f[2].split(' '); }
      else if (word === 'bass') cut(rest).forEach(function (p) { var w = p.split(/\s+/); S.bass[w[0]] = w.slice(1); });
      else if (word === 'drums') cut(rest).forEach(function (p) { var w = p.split(/\s+/); S.drums[w[0]] = { K: w[2], S: w[4], H: w[6] }; });
      else {
        f = rest.split(' ')[0];
        S[f][word] = cut(rest.slice(f.length + 1));
      }
    });
    var M = S.m = L.METERS[S.meter], at = 0;
    S.per = M.beats * M.div;
    S.stepSec = 60 / (S.bpm * M.mul) / M.div;
    S.barSec = S.stepSec * S.per;
    S.tonic = KEYS[S.key];
    S.swingOn = S.bpm < 110 ? 16 : 8;
    S.lilt = +(2 * S.swing / 100 - 1).toFixed(2);
    S.tune = {};
    Object.keys(S.lead).forEach(function (k) { S.tune[k] = S.lead[k].map(function (b) { return notesOf(b, M.q); }); });
    // every bar of the song in order; a scratch is a bar of its own
    S.secs = []; S.bars = [];
    S.form.forEach(function (word) {
      var m = /^(in|solo|end|[A-Z])(\d+)([xz]?)$/.exec(word), sec = { kind: m[1], n: +m[2], mark: m[3], i: S.secs.length, bar: at, step: at * S.per };
      S.secs.push(sec);
      for (var b = 0; b < sec.n; b++) S.bars.push({ sec: sec, n: b, step: (at + b) * S.per });
      at += sec.n;
      if (sec.mark === 'x') { S.bars.push({ sec: sec, n: sec.n, step: at * S.per, scratch: true }); at++; }
    });
    S.total = at * S.per;
    S.after = false;
    S.secs.forEach(function (s) { if (s.kind === 'solo') S.solo = s; if (s.kind === 'end') S.end = s; if (s.kind === 'B') S.last = s; });
    // a stick stays up for a whole number of bars (or half a very long one)
    S.flight = S.per;
    while (S.flight * S.stepSec < 1.5) S.flight *= 2;
    while (S.flight * S.stepSec > 2.9) S.flight /= 2;
    return (read[id] = S);
  };
  /* where a step really falls once the band swings it (the engine's own sum) */
  L.swung = function (S, step) {
    var pair = S.m.div * (S.swingOn === 8 ? 1 : 0.5), half = 0.5 * (1 + S.lilt);
    if (!S.lilt || pair < 1.5) return step;
    var p = step / pair, i = Math.floor(p + 1e-9), f = p - i;
    return (i + (f < 0.5 ? f * 2 * half : half + (f - 0.5) * 2 * (1 - half))) * pair;
  };
  /* the chord under a step: [root 0..11, third 3 or 4] */
  L.chordAt = function (S, step) {
    var b = S.bars[PK.clamp(Math.floor(step / S.per + 1e-6), 0, S.bars.length - 1)], k = b.sec.kind, list = S.chords[k] || S.chords[k === 'solo' ? 'B' : 'A'];
    if (k === 'in' || k === 'end') return [S.tonic, SCALES[S.scale][2]];
    var two = list[Math.min(b.n, b.sec.n - 1) % list.length].split(/\s+/), c = two[b.scratch ? two.length - 1 : Math.min(two.length - 1, Math.floor((step - b.step) / S.per * two.length))];
    var m = /^([b#]?\d)(?::(.+))?$/.exec(c), q = m[2] || '';
    return [PK.mod(S.tonic + semis(m[1]) + (b.sec.i > S.solo.i && b.sec !== S.end ? S.lift : 0), 12), q[0] === 'm' && q.slice(0, 3) !== 'maj' ? 3 : 4];
  };

  // ------------------------------------------------- a song for the engine
  function degree(s, scale) {
    var o = Math.floor(s / 12), r = PK.mod(s, 12), N = SCALES[scale], i = N.indexOf(r), a = '';
    if (i < 0) { i = N.indexOf(r - 1); a = '#'; }
    if (i < 0) { i = N.indexOf(r + 1); a = 'b'; }
    var marks = '';
    while (marks.length < Math.abs(o)) marks += o > 0 ? '\'' : ',';
    return a || marks ? a + (i + 1) + marks : i + 1;
  }
  function roman(c) {
    var p = c.split(':'), q = p[1] || '', m = /^([b#]?)(\d)$/.exec(p[0]), minor = q[0] === 'm' && q.slice(0, 3) !== 'maj';
    var s = m[1] + (minor ? ROMAN[+m[2]].toLowerCase() : ROMAN[+m[2]]);
    return q === 'm7b5' ? s + '\u00f8' : s + (minor ? q.slice(1) : q);
  }
  /* players whose home is not where the tune is written */
  var OCTAVE = { glock: 1, musicbox: 1, tinwhistle: 1, flute: 1, celesta: 1, bone: -1 };
  var NAMES = { 'in': 'count', A: 'verse', B: 'chorus', C: 'bridge', H: 'hour', W: 'wash', K: 'code', solo: 'solo', end: 'end' };

  /* The layers come in by the LOUD level, as sound.intensity 0, 0.2 ... 1: the
     tune is always there (the game opens and shuts it as you hit and miss),
     then bass, kick and hats, snare and chords, a second tune, and at five
     the whole crowd sings.  A chorus is always one layer ahead. */
  L.bandSong = function (S) {
    var M = S.m, per = S.per, sections = {}, order = [], seen = {}, after = false;
    function dots(n) { var s = ''; while (s.length < n) s += '.'; return s; }
    var boots = dots(per).split('').map(function (c, i) { return M.pulses.indexOf(i) >= 0 ? 'x' : '.'; }).join('');
    function bassLine(words) {
      var t = 0, out = [];
      words.forEach(function (w) {
        var m = /^(-|[R\d][',]*)([whqes])(\.?)$/.exec(w), d = LEN[m[2]] * (m[3] ? 1.5 : 1) * M.q, n = m[1];
        if (n !== '-') out.push([t, n[0] === 'R' ? (n.length > 1 ? '1,' : 1) : /^\d$/.test(n) ? +n : n, d * 0.9, 0.85]);
        t += d;
      });
      return out;
    }
    function put(name, sec) {
      seen[name] = (seen[name] || 0) + 1;
      if (seen[name] > 1) name += seen[name];
      sections[name] = sec;
      order.push(name);
    }
    S.secs.forEach(function (s) {
      var k = s.kind, n = s.n, src = 'ABC'.indexOf(k) >= 0 ? k : k === 'W' ? 'A' : 'B', hot = k === 'B' ? 0.2 : 0, b;
      var D = S.drums[k] || S.drums[k === 'solo' ? 'B' : 'A'] || {};
      var C = k === 'in' || k === 'end' ? ['1'] : k === 'H' ? ['5'] : k === 'K' ? ['1:m'] : S.chords[src], sec = { bars: n, chords: [] };
      for (b = 0; b < n; b++) sec.chords.push(C[b % C.length].split(/\s+/).map(roman).join(' '));
      if (after) sec.shift = S.lift;
      if (k === 'solo') after = true;
      if (S.tune[k]) {
        var notes = [];
        for (b = 0; b < n; b++) S.tune[k][b % S.tune[k].length].forEach(function (e) { notes.push([e.x + b * per, degree(e.p, S.scale), e.d, 0.8]); });
        sec.lead = { notes: notes, lo: 0 };
        sec.sings = { as: 'counter', notes: notes, lo: 1 - hot, vol: 0.7 };
        sec.counter = { notes: notes.filter(function (e) { return e[2] >= M.q; }), lo: 0.8 - hot, vol: 0.8 };
      }
      if (S.bass[k] || k === 'W') {
        var line = bassLine(S.bass[k] || S.bass.A), low = [];
        for (b = 0; b < n; b++) line.forEach(function (e) { low.push([e[0] + b * per, e[1], e[2], e[3]]); });
        sec.bass = { notes: low, lo: Math.max(0, 0.2 - hot) };
      }
      if ('ABCW'.indexOf(k) >= 0) sec.comp = { notes: S.strums === 'snare' ? (D.S || '....x...').toLowerCase() : S.strums, lo: 0.6 - hot };
      if (k === 'in' || k === 'end') sec.pad = { notes: 'hold', lo: 0 };
      sec.drums = [{ lo: 0, hi: 0.79, stomp: boots, vol: 0.5 }];
      if (k !== 'in' && k !== 'end' && k !== 'H') {
        var beat = { lo: 0.4 - hot, hi: 9 }, snare = { lo: 0.6 - hot, hi: 9 };
        if (/x/i.test(D.K || '')) beat.kick = D.K;
        if (/x/i.test(D.H || '')) beat.hat = D.H;
        if (/x/i.test(D.S || '')) snare.snare = D.S;
        if (beat.kick || beat.hat) sec.drums.push(beat);
        if (snare.snare) sec.drums.push(snare);
        if (k === 'B') sec.drums.push({ lo: 0.8, hi: 9, crash: 'x' + dots(per * 4 - 1) });
      }
      put(NAMES[k], sec);
      if (s.mark === 'x') {
        // the needle jumps: the last beat of the bar before, four times
        var again = [], tail = S.tune[k][(n - 1) % S.tune[k].length].filter(function (e) { return e.x >= per - M.div; });
        for (var r = 0; r < 4; r++) tail.forEach(function (e) { again.push([e.x - (per - M.div) + r * M.div, degree(e.p, S.scale), Math.min(e.d, M.div), 0.8]); });
        var four = function (one) { return one + one + one + one; };
        var x = { bars: 1, chords: [sec.chords[n - 1].split(' ').pop()], lead: { notes: again, lo: 0 }, sings: { as: 'counter', notes: again, lo: 0.8 },
                  drums: [{ lo: 0, hi: 9, kick: four('x' + dots(M.div - 1)) }, { lo: 0.4, hi: 9, snare: four('..x.'.slice(0, M.div)) }] };
        if (after) x.shift = S.lift;
        put('scratch', x);
      }
    });
    function who(i, oct) { return { i: i, oct: oct || 0 }; }
    var P = S.players;
    return { name: S.id, bpm: S.bpm * M.mul, key: S.key, scale: S.scale, beats: M.beats, div: M.div, swing: S.lilt, swingOn: S.swingOn, room: 'room',
             instruments: { lead: who(P[0], OCTAVE[P[0]]), sings: who(P[1]), counter: who(P[2], OCTAVE[P[2]]), comp: { i: P[3], gate: 0.6 }, pad: { i: P[3] }, bass: { i: P[4] } },
             kit: { kick: S.kit[0], snare: S.kit[1], hat: S.kit[2] }, sections: sections, order: order, once: true };
  };

  // ------------------------------------------------------------ the tempo
  /* Steps to seconds in straight pieces: from step s, which falls at t, each
     step lasts d.  Two pieces may meet at the same step with a hole in time
     between them; that is a rest, and in it the step stands still. */
  L.Tempo = function (sec) { this.k = [{ s: 0, t: 0, d: sec }]; };
  L.Tempo.prototype = {
    /* a step after a rest falls where the rest ends */
    time: function (s) {
      var k = this.k, i = k.length - 1;
      while (i > 0 && k[i].s > s + 1e-6) i--;
      return k[i].t + (s - k[i].s) * k[i].d;
    },
    step: function (t) {
      var k = this.k, i = k.length - 1;
      while (i > 0 && k[i].t > t) i--;
      var s = k[i].s + (t - k[i].t) / k[i].d;
      return i + 1 < k.length ? Math.min(s, k[i + 1].s) : s;
    },
    pace: function (s) {
      var k = this.k, i = k.length - 1;
      while (i > 0 && k[i].s > s + 1e-6) i--;
      return k[i].d;
    },
    /* stand still for ``sec`` as step s comes */
    rest: function (s, sec) {
      var from = this.time(s), d = this.pace(s), k = this.k.filter(function (x) { return x.s < s - 1e-6; }), later = this.k.filter(function (x) { return x.s > s + 1e-6; });
      later.forEach(function (x) { x.t += sec; });
      this.k = k.concat([{ s: s, t: from + sec, d: d, rest: sec }], later);
      return this;
    },
    /* from step s on, d seconds a step (what was planned after it is forgotten,
       all but the rests); over ``ease`` steps, if it is not to jump */
    speed: function (s, d, ease) {
      var from = this.time(s), was = this.pace(s), rests = this.k.filter(function (x) { return x.rest && x.s > s + 1e-6; }), n = ease || 0, i;
      this.k = this.k.filter(function (x) { return x.s < s - 1e-6; });
      if (!this.k.length) from = 0;
      for (i = 0; i < n; i++) {
        var dd = was + (d - was) * (i + 0.5) / n;
        this.k.push({ s: s + i, t: from, d: dd });
        from += dd;
      }
      this.k.push({ s: s + n, t: from, d: d });
      for (i = 0; i < rests.length; i++) this.rest(rests[i].s, rests[i].rest);
      return this;
    },
    /* the rest we are in, or null: {from, to} in seconds */
    resting: function (t) {
      for (var i = 1; i < this.k.length; i++) {
        var x = this.k[i];
        if (x.rest && t < x.t && t >= x.t - x.rest) return { from: x.t - x.rest, to: x.t, s: x.s };
      }
      return null;
    }
  };

  // ------------------------------------------------------------- the band
  /* One street's band for one run.  With ``own`` it keeps its own time, moved
     on by tick(dt): the tests and the picture studio have no ears.  Otherwise
     it follows PK.sound, whose clock runs whether anything can be heard or
     not.  now() is the second of the song that is being HEARD. */
  L.Band = function (S, own) {
    this.S = S; this.own = !!own;
    this.tempo = new L.Tempo(S.stepSec);
    this.data = L.bandSong(S);
    this.lifted = true;               // is the last chorus in its new key?
    this.pos = 0; this.from = 0; this.on = false; this.gate = 0; this.level = 0; this.deck = null; this.fast = 0;
  };
  L.Band.prototype = {
    /* the song from a step on, as the engine wants it: every event moved to
       where the tempo map puts it.  (compile() keeps what it has worked out
       for as long as the song object lives, so what we move stays moved.) */
    cook: function (step, clicks) {
      var S = this.S, song = {}, k, self = this;
      for (k in this.data) song[k] = this.data[k];
      var c = PK.Sound.compile(song), T0 = this.tempo.time(step);
      c.ev.forEach(function (e) { e.s = e.t / S.stepSec; e.l = e.d / S.stepSec; });
      c.ev = c.ev.filter(function (e) { return e.s >= step - 0.3; });
      (clicks || []).forEach(function (q) { c.ev.push({ s: q[0], l: 1, p: 'drums', i: q[1], n: null, v: q[2], lo: 0, hi: 9, bar: Math.max(0, Math.floor(q[0] / S.per)), click: 1 }); });
      this.song = song; this.c = c; this.from = T0;
      this.key(this.lifted);
      this.lay(-1e9);
      c.ev.sort(function (a, b) { return a.t - b.t; });
      void self;
      return song;
    },
    /* put every event from ``step`` on where it now belongs */
    lay: function (step) {
      var c = this.c, T = this.tempo, T0 = this.from, per = this.S.per;
      for (var i = 0; i < c.ev.length; i++) {
        var e = c.ev[i];
        if (e.s < step) continue;
        e.t = T.time(e.s) - T0; e.d = Math.max(0.03, e.l * T.pace(e.s));
      }
      c.bars.forEach(function (b, n) { b.t = T.time(n * per) - T0; });
      c.len = T.time(this.S.total) - T0;
    },
    retime: function (step) { if (this.c) this.lay(step); },
    /* the last chorus up in its new key, or not */
    key: function (up) {
      this.lifted = up;
      if (!this.c) return;
      var S = this.S, from = S.solo.step + S.solo.n * S.per - 0.3, by = up ? 0 : -S.lift;
      this.c.ev.forEach(function (e) {
        if (e.n === null || e.n === undefined || e.s < from) return;
        if (e.n0 === undefined) e.n0 = e.n;
        e.n = e.n0 + by;
      });
    },
    /* have the instruments made before they are wanted */
    prepare: function (done) { if (this.own) { if (done) done(); return; } PK.sound.prepare(this.data, done); },
    /* From ``step``, after ``lead`` seconds of nothing but the clicks asked
       for ([[step, drum, how loud], ...], which may lie before it). */
    play: function (step, lead, clicks, fade) {
      this.cook(step, clicks);
      this.on = true;
      this.pos = this.from - (lead || 0);
      this.deck = null;
      if (!this.own) PK.sound.music(this.song, { fade: fade === undefined ? 0.06 : fade, lead: lead || 0, restart: true });
    },
    /* the shell is playing our song already (the title screen does) */
    join: function () { this.cook(0); this.on = true; this.pos = 0; return this.song; },
    tick: function (dt) {
      if (!this.on) return;
      if (this.own) { this.pos += dt; return; }
      var s = PK.sound, d = s.deck;
      if (!s.song || s.song.data !== this.song) { if (this.stray) this.stray(); return; }
      // a new deck starts with every fader up: put them where they belong
      if (d && d !== this.deck) { this.deck = d; if (this.mixed) { this.loud(this.level, 0.01); this.tune(this.gate, 0.01); } }
      this.pos = Math.max(this.pos, s.songTime() - s.latency + this.from);
    },
    now: function () { return this.pos; },
    /* right now, finer than a frame: for a finger that has just landed */
    exact: function () {
      var s = PK.sound;
      if (this.own || !this.on || !s.song || s.song.data !== this.song) return this.pos;
      return s.songTime() - s.latency + this.from;
    },
    stop: function (fade) { this.on = false; if (!this.own) PK.sound.music(null, { fade: fade === undefined ? 0.4 : fade }); },
    hold: function (on) { if (!this.own) PK.sound.pause(on); },

    // ------------------------------------------------------------ the desk
    /* The engine evens loudness out, so layers alone would make a loud street
       hardly louder than a quiet one: the level rides the volume as well. */
    loud: function (level, sec) {
      this.level = level; this.mixed = true;
      if (this.own) return;
      PK.sound.intensity(level / 5);
      this.fader(this.shut ? 0 : Math.pow(10, L.RIDE[level] / 20), sec === undefined ? S_BEAT(this) : sec);
    },
    fader: function (v, sec) {
      var d = PK.sound.deck, c = PK.sound.ctx;
      if (!d || d.ghost || !c || !d.out) return;
      [d.out.gain, d.wet.gain].forEach(function (g) { g.cancelScheduledValues(c.currentTime); g.setTargetAtTime(v, c.currentTime, Math.max(0.003, sec / 3)); });
    },
    /* the tune's own gate: open while you are hitting it */
    tune: function (v, sec) { this.gate = v; this.mixed = true; if (!this.own) PK.sound.part('lead', v, sec === undefined ? 0.03 : sec); },
    /* not a sound (true), or everybody again */
    hush: function (on, sec) {
      this.shut = on;
      if (!this.own) this.fader(on ? 0 : Math.pow(10, L.RIDE[this.level] / 20), sec === undefined ? 0.02 : sec);
    }
  };
  L.RIDE = [-10, -8, -6, -4, -2, 0];
  function S_BEAT(band) { return band.S.m.div * band.S.stepSec; }
})(typeof window !== 'undefined' ? window : globalThis);
