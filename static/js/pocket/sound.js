/* POCKET WORLDS -- sound: a mixer, a bank of effects, and a band.

   There is not one recording in it.  Instruments, drums, crowds and crashes
   are worked out sample by sample when they are first wanted (in a Worker,
   so nothing stutters), the effects are little scores for those and a few
   oscillators, and the music is written by rules -- or by hand -- and played
   live, so it can follow the game: thicken as the run heats up, duck under
   an explosion, end on its own last chord.  tools/pocket/soundcheck.js
   listens to all of it, measures it, and draws the songs as piano rolls.

     PK.sound = new PK.Sound();             one, made by the app ({lite: true}
                                            on a slow phone, or sound.lite())
     sound.unlock()                         inside any touch (it also listens
                                            for touches by itself)

   EFFECTS
     sound.play('coin', {step: combo})      step climbs a five-note ladder, in
                                            the key of the music
       also: vol (1), pitch (semitones), rate (as a tape: speed and pitch),
       pan (-1..1), delay (sec), wet (0..1).  -> {stop(sec)} or null.
       Safe to call at any time with anything; 'star' takes step 1, 2, 3 and
       'tension' how far it is pulled.
       panel  ui ok back tick count go beep alarm buzz_wrong error whistle
              stamp page paper typewriter camera clapper tape_rewind cash
       good   coin gem pickup star perfect great good miss merge grow shrink
              powerup powerdown magnet shield magic sparkle chime ding bell
              teleport reveal secret
       moves  pop pop2 bubble bloop plop gulp boing spring jump double_jump
              land land_soft slide whoosh whoosh_big swipe slice combo_break
              near_miss stretch tension snap release
       hits   thud crash smash brick glass wood metal clang drum cymbal gong
              knock splat splash crunch munch plate plate_smash dice hurt
              lose_life footstep footstep_grass footstep_metal dig dig_stone
              dig_metal
       power  zap laser freeze thaw fire explode firework rocket wind_gust
              thunder steam vacuum clockwork honk honk_big squeal_tyres
       house  brush rope creak door trapdoor curtain roll
       alive  meow quack moo woof squeak ghost dragon applause
              applause_small cheer gasp laugh boo
       ends   win lose record
     var w = sound.loop('wind', {vol, pitch, pan});  w.set({...});  w.stop(sec)
       rolling wind engine rain river waves fire hum machine siren birds night
       bubbles train vacuum skate drill boil clock heart static copter jet
       shimmer drone vinyl, and the audiences: crowd crowd_excited party
     sound.register('squish', function (s) {
       s.tone({f: 300, to: 90, dur: 0.12, vol: 0.3});
       s.noise({kind: 'lp', f: 900, dur: 0.08, at: 0.02, vol: 0.3});
       s.note('marimba', 72, {at: 0.05});
     }, {tuned: true, wet: 0.2, duck: [0.3, 0.5]})        (the whole bench is
                                            described above "function Shot")
     sound.stinger('win')                   a flourish in the music's own key
                                            and time: win lose star reveal
                                            start tada danger
     PK.Sound.effects(), .loops(), .instruments(), .drums() list the names.

   MUSIC
     sound.music({style: 'lofi', seed: 3}, {fade: 0.6})   a band and a number;
       also key, scale, bpm, mood (-1 gloomy .. 1 sunny), energy (0..1) and
       length (sec).  Or a finished song, or null for silence.  o.lead: a
       count-in in seconds; o.at: 'bar' waits for this song's bar to end;
       o.restart.  The same request while it is playing changes nothing.
     The bands: chip lofi orchestral march latin samba funk disco spooky
       western surf swing reggae synthwave folk celtic eastasian desert waltz
       tango jungle ambient toybox pirate space circus carnival medieval bossa
       gospel                               (PK.STYLES)
     sound.intensity(0..1)                  0 pads and a little percussion, 0.5
                                            bass and groove, 1 everybody; heard
                                            from the next bar
     sound.duck(amount, sec)   sound.lowpass(0..1)   sound.part('lead', vol)
     sound.pause(true|false)                holds the song and its beat; effects
                                            still play (a pause menu)
     sound.setMusic(0..1)  sound.setSfx(0..1)  sound.suspend()  sound.resume()
     sound.prepare(song, done)              makes its instruments beforehand;
                                            or a list of effects' names
     sound.reset()                          between runs: loops, effects and
                                            listeners go, the music may stay

   TIME
     sound.beat                             the beat you are hearing, as a
                                            float: 0 as the song starts.  Read
                                            it every frame; it is smooth, never
                                            runs backwards, and goes on with
                                            the sound off, locked or missing
     sound.bpm  sound.beatLength  sound.onBeat(fn(n)) -> off()  sound.onBar(fn)
     sound.update()                         at the top of a frame, if a beat must
                                            be told in the very frame it falls
     sound.where()                          {bar, beat, section, chord}
     sound.onEnd(fn)                        when a song with once: true is over
     sound.songTime()                       seconds into the song on the audio
                                            clock: judge taps against this
     sound.latency                          and this much later it is heard
     sound.song.events() (or PK.songEvents(song)) every note there is:
       {t (sec), dur, beat, bar, section, part, inst, midi, degree, vel, drum}

   SONGS AS DATA.  compose() returns, and music() plays, plain objects:

     {
       name: 'Kite Weather', bpm: 104, key: 'D', scale: 'dorian',
       beats: 4, div: 4,            beats in a bar, steps in a beat (these are
                                    the usual sixteenths; a jig is 2 and 6, a
                                    waltz 3 and 4, a gospel shuffle 4 and 3)
       swing: 0.2, swingOn: 16,     0 straight .. 0.33 triplets .. 0.6; swingOn
                                    8 swings the eighths instead
       instruments: {lead: 'flute', bass: 'finger', comp: 'epiano',
                     pad: {i: 'strings', vol: 0.8}, arp: 'harp', counter: 'clarinet'},
       kit: {kick: 'kick_soft'},    a name for a drum -> which drum
       room: 'hall', echo: [0.75, 0.2],     reverb (room club hall church cave
                                    plate spring open); echo in beats, how much
       loose: 5,                    how far from the grid (ms) the band strays,
                                    all but the tune and the drums
       bed: 'vinyl',                a loop that goes on underneath it all
       sections: {
         verse: {
           bars: 8,
           chords: ['i', 'VII', 'VI', 'iv v'],      a bar each, round and round;
                                                    two in one entry share it
           drums: {kick: 'x...x...x...x...', snare: '....x.......x...', hat: 'x.x.x.x.x.x.x.xo'},
           bass:  '1 . . 1 5 . 3 . | 1 . 5 . 8 . 5 >',
           lead:  '5 - 6 5 3 - . . | 4 3 2 1 2 - . .',
           comp:  'x--.x--.', pad: 'hold', arp: '0.1.2.1.'
         },
         chorus: {...}
       },
       order: ['intro', 'verse', 'chorus', 'verse'], loop: 1, once: false
     }

     chords   roman numerals (i ii7 V7 bVII viio IVmaj7 Isus4 I9 I6 I5 V7/V
              V/7 = its seventh in the bass) or names (Dm7).  In a minor scale
              VI and VII mean the big flat ones, as everybody writes them
     notes    lead and counter: degrees of the key.  1 is the tonic, 8 the
              octave; 3' up an octave, 5, down one; b and # bend the scale's
              own note.  A bar's words share it evenly, so eight words are
              eighths and sixteen sixteenths; | ends a bar; - holds, . rests,
              [1 2 3] fit in one place, 1+3 sound together; 5! loud, 5? soft,
              5~ slides from the note before.  Or a list: [[step, degree,
              steps long, level 0..1], ...], steps counted from the section's
              start (fractions are fine)
     bass     the same, but 1 is the root of the chord, whichever it is; > and
              < are the steps just below and above the next root, >1 that root
              itself come early, x a dead note (a click of the string)
     drums    a letter a step: x hit, X accent, o soft (for the hat: open),
              1-9 levels, f flam, r two quick ones, R four.  Short patterns go
              round.  Or a band's own groove: 'samba', or 'samba.1' for what its
              drummer does in the chorus.  Or a list of layers, each with lo and
              hi: the intensities between which it plays.  See Sound.drums()
     comp, pad  a letter a step: x the chord, b its bass, t its top, d and u a
              strum down and up, - hold, . rest; or 'hold'
     arp      a figure a step: 0 the chord's lowest note, 1 the next ... past
              the top it goes on an octave up; or up down updown alberti
     any part may be {notes: ..., vol, oct, inst, gate, follow: 'key' or
              'chord', lo, hi} instead: lo and hi are the intensities it plays
              between (left alone: pads always, arp from 0.2, bass 0.35, comp
              0.45, lead 0.68, counter 0.84).  A section may have shift
              (semitones), vol, and use: {lead: 'violin'} for another player
     once: true plays it through; otherwise it goes back to order[loop].

     players    keys: epiano piano honky toypiano clav harpsichord organ pipes
                calliope accordion melodica harmonica fm.  Struck: musicbox
                celesta glock vibes marimba xylo kalimba steeldrum bell timp.
                Plucked: pluck nylon steel twang mute banjo mandolin uke harp koto
                oud lute sitar pizz.  Bowed and sung: strings spic violin fiddle
                cello erhu hurdy choir ooh.  Blown: flute recorder tinwhistle
                shaku ney panpipe clarinet shawm bassoon trumpet mutet horn brass
                bone tuba whistle.  Machines: pad warm halo square pulse chip
                chipsq chiptri saw supersaw theremin.  Basses: finger slap upright
                sub synthbass reese bass808
     drums      kick kick_hard kick_soft kick_808 kick_chip stomp, snare
                snare_tight snare_fat snare_march snare_brush snare_chip brush,
                clap snap rim stick, hat (hat_open hat_foot) hat_chip ride crash
                swell gong, shaker tamb sleigh cowbell agogo_hi agogo_lo triangle
                triangle_mute zill, block_hi block_lo clave castanet guiro hoof
                whip, conga_hi conga_lo conga_mute conga_slap bongo_hi bongo_lo
                tom_hi tom tom_lo taiko taiko_rim, surdo surdo_mute tamborim
                cuica, bodhran bodhran_tap, dum tek ka, tabla_na tabla_ge, roll   */
(function (global) {
  'use strict';
  var PK = global.PK;

  /* =================================================================== 1
     THE FOUNDRY.  Every instrument, drum, crash and crowd is worked out
     sample by sample into a short buffer, once, and from then on played
     back at whatever pitch is asked for: two light nodes a note on the
     phone, where building it live would take a dozen.  This one function is
     also the whole text of a Web Worker (see Smith), so the working-out
     stays off the main thread -- which is why it may not refer to anything
     outside itself.

       F.make(name, zone)  -> {sr, ch: [Float32Array, ...], loop: [a, b]}
       F.V[name]           what is known about it (range, release, ...)  */
  function Foundry() {
    'use strict';
    var TAU = Math.PI * 2, V = Object.create(null), twice = [];   // twice: names given out two times over, a mistake

    // ------------------------------------------------------------- tools
    function dice(seed) {
      var s = (Math.imul(seed | 0, 2654435761) + 1013904223) >>> 0;
      return function () {
        s = (s + 0x6D2B79F5) >>> 0;
        var t = Math.imul(s ^ (s >>> 15), s | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }
    function hz(m) { return 440 * Math.pow(2, (m - 69) / 12); }
    function blank(sec, sr) { return new Float32Array(Math.max(32, Math.ceil(sec * sr))); }
    function hiss(n, r) { var x = new Float32Array(n); for (var i = 0; i < n; i++) x[i] = r() * 2 - 1; return x; }
    function add(dst, src, k, at) {
      at = Math.round(at || 0);
      for (var i = 0, n = Math.min(src.length, dst.length - at); i < n; i++) dst[i + at] += src[i] * k;
      return dst;
    }
    function gain(x, k) { for (var i = 0; i < x.length; i++) x[i] *= k; return x; }
    function peakOf(x) { var p = 0; for (var i = 0; i < x.length; i++) { var a = x[i] < 0 ? -x[i] : x[i]; if (a > p) p = a; } return p; }
    function unit(x, to) { var p = peakOf(x); return p ? gain(x, (to || 1) / p) : x; }
    function drive(x, k) { for (var i = 0, n = Math.tanh(k); i < x.length; i++) x[i] = Math.tanh(x[i] * k) / n; return x; }

    /* a filter that can sweep: 'lp' 'bp' 'hp', from f0 to f1 over sec */
    function sift(x, sr, kind, f0, q, f1, sec) {
      var c1 = 0, c2 = 0, k = 1 / (q || 0.707), g, a1 = 0, a2 = 0, a3 = 0, n = x.length;
      var way = f1 ? Math.log(f1 / f0) : 0, S = (sec || n / sr) * sr;
      for (var i = 0; i < n; i++) {
        if (i === 0 || (way && !(i & 15))) {
          g = Math.tan(Math.PI * Math.min(0.47, f0 * Math.exp(way * Math.min(1, i / S)) / sr));
          a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2;
        }
        var v3 = x[i] - c2, v1 = a1 * c1 + a2 * v3, v2 = c2 + a2 * c1 + a3 * v3;
        c1 = 2 * v1 - c1; c2 = 2 * v2 - c2;
        x[i] = kind === 'lp' ? v2 : (kind === 'bp' ? v1 * k : x[i] - k * v1 - v2);
      }
      return x;
    }
    /* a lift (or a dip) round one frequency: the resonance of a body */
    function bump(x, sr, f, q, db) {
      if (f > sr * 0.45) return x;
      var A = Math.pow(10, db / 40), w = TAU * f / sr, al = Math.sin(w) / (2 * q), c = -2 * Math.cos(w);
      var a0 = 1 + al / A, b0 = (1 + al * A) / a0, b1 = c / a0, b2 = (1 - al * A) / a0, a2 = (1 - al / A) / a0;
      var x1 = 0, x2 = 0, y1 = 0, y2 = 0;
      for (var i = 0; i < x.length; i++) {
        var v = x[i], y = b0 * v + b1 * x1 + b2 * x2 - b1 * y1 - a2 * y2;
        x2 = x1; x1 = v; y2 = y1; y1 = y; x[i] = y;
      }
      return x;
    }
    /* loudness over time: up in a, held for hold, then down 60 dB in t60 */
    function shape(x, sr, a, t60, hold) {
      var n = x.length, A = Math.max(1, a * sr), H = A + (hold || 0) * sr, r = Math.pow(0.001, 1 / (t60 * sr)), e = 1;
      for (var i = 0; i < n; i++) {
        if (i < A) x[i] *= i / A; else { if (i > H) e *= r; x[i] *= e; }
      }
      return x;
    }
    /* no click at the end */
    function tail(x, sr, sec) {
      var n = Math.min(x.length, Math.round((sec || 0.012) * sr));
      for (var i = 0; i < n; i++) x[x.length - 1 - i] *= i / n;
      return x;
    }
    /* a burst of filtered noise laid into dst */
    function puff(dst, sr, r, o) {
      var len = Math.min(dst.length - Math.round((o.at || 0) * sr), Math.ceil(((o.a || 0) + (o.hold || 0) + o.t * 1.15) * sr));
      if (len < 8) return dst;
      var x = hiss(len, r);
      if (o.hp) sift(x, sr, 'hp', o.hp, 0.7);
      if (o.f) sift(x, sr, o.kind || 'bp', o.f, o.q || 0.8, o.f1, o.sec || o.t);
      shape(x, sr, o.a || 0.0008, o.t, o.hold);
      return add(dst, x, o.g, (o.at || 0) * sr);
    }
    /* struck things: a list of [ratio, level, seconds to fall 60 dB] */
    function ring(dst, sr, f, list, k, at) {
      at = Math.round((at || 0) * sr);
      for (var j = 0; j < list.length; j++) {
        var p = list[j], w = TAU * f * p[0] / sr;
        if (w > 2.85 || !p[1]) continue;
        var R = Math.pow(0.001, 1 / (p[2] * sr)), c = 2 * R * Math.cos(w), R2 = R * R, ph = p[3] || 0;
        var y1 = Math.sin(ph) * p[1] * k, y2 = Math.sin(ph - w) / R * p[1] * k, n = Math.min(dst.length - at, Math.ceil(p[2] * sr * 1.25));
        for (var i = 0; i < n; i++) { dst[at + i] += y1; var y = c * y1 - R2 * y2; y2 = y1; y1 = y; }
      }
      return dst;
    }
    /* a skin: a sine that falls from f0 to f1 (time constant tau) as it fades */
    function skin(dst, sr, f0, f1, tau, t60, k, at, ph) {
      at = Math.round((at || 0) * sr);
      var R = Math.pow(0.001, 1 / (t60 * sr)), e = k, n = Math.min(dst.length - at, Math.ceil(t60 * sr * 1.25));
      var d = 1, D = Math.exp(-1 / (tau * sr)), p = ph || 0;
      for (var i = 0; i < n; i++) {
        dst[at + i] += Math.sin(p) * e * (i < 24 ? i / 24 : 1);
        p += TAU * (f1 + (f0 - f1) * d) / sr; d *= D; e *= R;
      }
      return dst;
    }
    /* how loud it seems: highs lifted, rumble left out, the loudest eighth
       of a second.  Everything pitched is brought to the same level by it. */
    function loud(ch, sr) {
      var c = Math.exp(-TAU * 95 / sr), s = Math.exp(-TAU * 1800 / sr), win = Math.round(sr * 0.125), best = 0, acc = [];
      ch.forEach(function (x) {
        var lo = 0, sh = 0, e = 0, w = 0;
        for (var i = 0; i < x.length; i++) {
          lo = x[i] + (lo - x[i]) * c;
          var h = x[i] - lo;
          sh = h + (sh - h) * s;
          h += (h - sh) * 0.5;
          e += h * h;
          if ((i + 1) % win === 0) { acc[w] = (acc[w] || 0) + e; w++; e = 0; }
        }
        if (!w) acc[0] = (acc[0] || 0) + e;
      });
      for (var j = 0; j < acc.length; j++) if (acc[j] > best) best = acc[j];
      return Math.sqrt(best / win / ch.length);
    }
    function level(ch, sr, to) {
      var k = to / (loud(ch, sr) || 1), p = 0;
      ch.forEach(function (x) { p = Math.max(p, peakOf(x)); });
      if (p * k > 1) k = 1 / p;
      ch.forEach(function (x) { gain(x, k); });
      return ch;
    }

    // ----------------------------------------------- things that sustain
    /* One cycle from its harmonics.  Phases are scattered (the same way every
       time) so many partials do not pile up into one sharp peak. */
    function cycle(h, f, sr, top) {
      var N = 2048, t = new Float32Array(N + 1), K = Math.min(120, Math.floor(Math.min(sr * 0.46, top || 15000) / f));
      for (var k = 1; k <= Math.max(1, K); k++) {
        var a = typeof h === 'function' ? h(k, k * f) : (h[k - 1] || 0);
        if (!a) continue;
        var w = TAU * k / N, c = 2 * Math.cos(w), ph = k === 1 ? 0 : (k * k * 2.399) % TAU, y1 = Math.sin(ph) * a, y2 = Math.sin(ph - w) * a;
        for (var i = 0; i < N; i++) { t[i] += y1; var y = c * y1 - y2; y2 = y1; y1 = y; }
      }
      t[N] = t[0];
      return t;
    }
    /* A bowed, blown, sung or buzzing note.  Everything that moves in it --
       each player's tuning, vibrato, swell -- goes round a whole number of
       times in the loop, so the loop has no seam at all.
         h       harmonics: fn(k, Hz) or a list
         open    [from, to, sec] how the tone opens: dark cycle to bright one
         dark    the closed tone's harmonics (default: h, but duller)
         n det   players, and how far apart they tune (cents)
         vib     [per second, cents, sec before it starts]
         am      [per second, depth]
         air     [level, Hz (or a multiple of f if under 40), q, puff at the start]
         scoop   [cents, sec] starts this far off and slides in
         wide    0..1 how far apart they stand */
    function wave(o, f, seed) {
      var sr = o.sr || 32000, r = dice(seed), cyc = 2 * Math.max(3, Math.round(f * (o.L || 2) * Math.min(1.6, Math.max(1, Math.sqrt(150 / f))) / 2));
      var Ls = Math.round(cyc * sr / f), As = Math.round((o.A || 0.3) * sr), N = As + Ls, per = sr / Ls, base = o.sub ? 0.5 : 1;
      var bright = o.table ? o.table() : cycle(o.h, f * base, sr, o.top), dark = null, op = o.open;
      if (op) dark = cycle(o.dark || function (k, F) {
        var a = typeof o.h === 'function' ? o.h(k, F) : (o.h[k - 1] || 0);
        return a / (1 + Math.pow(F / (o.shut || f * 2.2), 2));
      }, f * base, sr, o.top);
      var n = o.n || 1, wide = o.wide || 0, L = new Float32Array(N), R = wide ? new Float32Array(N) : null, i, still = bright;
      if (dark) { still = new Float32Array(2049); for (i = 0; i <= 2048; i++) still[i] = bright[i] * op[1] + dark[i] * (1 - op[1]); }
      var vr = o.vib ? Math.max(1, Math.round(o.vib[0] / per)) : 0, on = o.vib ? (o.vib[2] || 0.05) * sr : 1;
      for (var v = 0; v < n; v++) {
        var at = n > 2 ? v / (n - 1) * 2 - 1 : (v ? 1 : (n > 1 ? -0.25 : 0));
        var cents = (o.set ? o.set[v] : at * (o.det || 0) + (n > 2 ? (r() - 0.5) * (o.det || 0) * 0.4 : 0));
        // the nearest pitch that closes the loop exactly
        var turns = Math.round(cyc * base * Math.pow(2, cents / 1200)), inc = turns / Ls, ph = v || o.sub ? r() * 40 : 0;
        var m = vr ? Math.max(1, vr + (n > 1 ? Math.round((r() - 0.5) * 3) : 0)) : 0, vw = TAU * m / Ls, vc = 2 * Math.cos(vw), vp = r() * TAU;
        var dep = vr ? f * base * (Math.pow(2, o.vib[1] / 1200) - 1) / (TAU * m * per) : 0;
        var s1 = Math.sin(vp - As * vw), s2 = Math.sin(vp - (As + 1) * vw);
        var am = o.am ? o.am[1] : 0, ar = o.am ? Math.max(1, Math.round(o.am[0] / per) + (n > 2 ? v % 3 - 1 : 0)) : 1, aw = TAU * ar / Ls, ac = 2 * Math.cos(aw),
          ap = o.am ? (n > 1 ? r() * TAU : 0) : 0;
        var q1 = Math.sin(ap - As * aw), q2 = Math.sin(ap - (As + 1) * aw);
        var pan = n > 1 ? at * wide : 0, gl = Math.cos((pan + 1) * Math.PI / 4), gr = Math.sin((pan + 1) * Math.PI / 4);
        // the ones in the middle carry the tune: a chorus that only shimmers at its edges does not flutter
        var own = o.mix ? o.mix[v] : (n > 3 ? 1 - 0.5 * Math.abs(at) : (n === 2 && v ? 0.42 : 1));
        gl *= own; gr *= own;
        var sc = o.scoop ? (Math.pow(2, o.scoop[0] / 1200) - 1) * f * base / sr : 0, sd = o.scoop ? Math.exp(-1 / (o.scoop[1] * 0.4 * sr)) : 0;
        var p0 = 1000 + ph - (sc ? sc / (1 - sd) : 0), p, j, b, y, z, k;
        // the first moments, while everything is still on the move...
        for (i = 0; i < As; i++) {
          y = vc * s1 - s2; s2 = s1; s1 = y;
          z = ac * q1 - q2; q2 = q1; q1 = z;
          p0 += sc; sc *= sd;
          p = p0 + inc * i + (i < on ? 0 : dep * y * Math.min(1, (i - on) / Math.max(1, As - on)));
          p = (p - (p | 0)) * 2048; j = p | 0; p -= j;
          b = bright[j] + (bright[j + 1] - bright[j]) * p;
          if (dark) {
            k = op[1] + (op[0] - op[1]) * Math.exp(-i / (op[2] * 0.33 * sr));
            b = b * k + (dark[j] + (dark[j + 1] - dark[j]) * p) * (1 - k);
          }
          b *= 1 - am * (0.5 + 0.5 * z);
          L[i] += b * gl; if (R) R[i] += b * gr;
        }
        // ...and the long steady part, from one settled cycle
        for (; i < N; i++) {
          y = vc * s1 - s2; s2 = s1; s1 = y;
          z = ac * q1 - q2; q2 = q1; q1 = z;
          p = p0 + inc * i + dep * y;
          p = (p - (p | 0)) * 2048; j = p | 0;
          b = (still[j] + (still[j + 1] - still[j]) * (p - j)) * (1 - am * (0.5 + 0.5 * z));
          L[i] += b * gl; if (R) R[i] += b * gr;
        }
      }
      var ch = R ? [L, R] : [L], mx = 0;
      ch.forEach(function (x) { mx = Math.max(mx, peakOf(x)); });
      ch.forEach(function (x) {
        gain(x, 0.8 / (mx || 1));
        if (o.air) {
          // the breath repeats with the loop too: filter it twice round and keep the second lap
          var lap = hiss(Ls, r), two = new Float32Array(Ls * 2), F = o.air[1] < 40 ? f * o.air[1] : o.air[1];
          two.set(lap); two.set(lap, Ls);
          sift(two, sr, 'bp', Math.min(F, sr * 0.42), o.air[2] || 1);
          var ga = o.air[0] * 3, pf = o.air[3] || 0;
          for (i = 0; i < N; i++) x[i] += two[Ls + ((i - As) % Ls + Ls) % Ls] * ga * (1 + pf * Math.exp(-i / (0.03 * sr)));
        }
        // the very start, so nothing clicks however hard the note is hit
        var on2 = Math.max(8, (o.on || 0.004) * sr);
        for (i = 0; i < on2; i++) x[i] *= i / on2;
      });
      return { sr: sr, ch: ch, loop: [As, As + Ls] };
    }

    // --------------------------------------------------- strings, plucked
    /* A string as a loop of delay that loses a little every time round, the
       highs sooner: t is how long the note rings (60 dB, at A3), th how long
       4 kHz does.  The pluck itself is one cycle drawn from its harmonics
       (where along the string, how sharp the pick), so every pitch has the
       same voice instead of whatever a burst of noise happened to hold. */
    function strand(o, f, sr, N, r, cents, k) {
      f *= Math.pow(2, (cents || 0) / 1200);
      var out = new Float32Array(N), T = (o.t || 2) * Math.pow(220 / f, o.tk === undefined ? 0.45 : o.tk), wh = TAU * Math.min(4000, sr * 0.3) / sr;
      var g0 = Math.pow(10, -3 / (f * T)), gh = Math.pow(10, -3 / (f * (o.th || 0.3))), q = (1 - Math.pow(Math.min(1, gh / g0), 2)) / (2 * (1 - Math.cos(wh))), M = 1;
      while (q > 0.24 && M < 6) { M++; q = (1 - Math.pow(Math.min(1, gh / g0), 2 / M)) / (2 * (1 - Math.cos(wh))); }
      var s = (1 - Math.sqrt(Math.max(0, 1 - 4 * Math.min(0.25, q)))) / 2;
      var D = sr / f - M * s, n = Math.max(2, Math.floor(D - 0.3)), fr = D - n, ap = (1 - fr) / (1 + fr);
      var line = new Float32Array(n), K = Math.floor(Math.min(sr * 0.45, 14000) / f), i, j;
      for (var h = 1; h <= K; h++) {
        var F = h * f, a = Math.sin(Math.PI * h * (o.p || 0.2)) * Math.pow(h, -(o.sl || 1)) / (1 + Math.pow(F / (o.fc || 5000), 3));
        if (Math.abs(a) < 1e-4) continue;
        var ph = h * h * 0.7 + (o.rough || 0.15) * r() * TAU, w = TAU * h / (sr / f), c = 2 * Math.cos(w), y1 = Math.sin(ph) * a, y2 = Math.sin(ph - w) * a;
        for (i = 0; i < n; i++) { line[i] += y1; var y = c * y1 - y2; y2 = y1; y1 = y; }
      }
      var zs = [0, 0, 0, 0, 0, 0], ax = 0, ay = 0, buzz = o.buzz || 0;
      for (i = 0, j = 0; i < N; i++) {
        var v = line[j];
        out[i] = v;
        for (var m = 0; m < M; m++) { var u = v; v = (1 - s) * v + s * zs[m]; zs[m] = u; }
        ay = ap * v + ax - ap * ay; ax = v;
        v = ay * g0;
        // a curved bridge (sitar): the string keeps touching it and brightens itself again
        if (buzz && v > 0) v -= buzz * v * v;
        line[j] = v;
        if (++j === n) j = 0;
      }
      return k === undefined ? out : gain(out, k);
    }
    function string(o, f, seed) {
      var sr = o.sr || 44100, r = dice(seed), T = (o.t || 2) * Math.pow(220 / f, o.tk === undefined ? 0.45 : o.tk);
      var N = Math.round(Math.min(o.max || 3.2, Math.max(0.35, T * 0.95)) * sr), x = new Float32Array(N);
      (o.set || [0]).forEach(function (c, i) {
        add(x, strand(o, f * (o.oct && i === (o.set || [0]).length - 1 ? 2 : 1), sr, N, r, c), i ? (o.second || 0.8) : 1, i * (o.lag || 0) * sr);
      });
      if (o.kin) o.kin.forEach(function (m) {
        // strings that nobody touched, ringing along
        var y = strand({ t: 4, th: 1.2, p: 0.3, sl: 0.9, fc: 4000 }, f * m, sr, N, r, 0);
        for (var i = 0; i < N; i++) y[i] *= Math.min(1, i / (0.25 * sr));
        add(x, y, 0.10);
      });
      unit(x, 0.8);
      if (o.pick) puff(x, sr, r, { f: o.pick[1], q: 0.9, t: o.pick[2] || 0.02, g: o.pick[0] });
      if (o.thump) skin(x, sr, o.thump[0] * 1.3, o.thump[0], 0.02, o.thump[1], o.thump[2]);
      (o.body || []).forEach(function (b) { bump(x, sr, b[0], b[1], b[2]); });
      if (o.hp) sift(x, sr, 'hp', o.hp, 0.7);
      if (o.dirt) drive(unit(x, 1), o.dirt);
      tail(x, sr, Math.min(0.25, N / sr * 0.3));
      for (var i = 0; i < 12; i++) x[i] *= i / 12;
      return { sr: sr, ch: [x], loop: null };
    }

    // ------------------------------------------------------ things struck
    /* bars, tines, bells, rods: partials that need not be harmonic */
    function struck(o, f, seed) {
      var sr = o.sr || 44100, r = dice(seed), t = Math.pow(o.at / f, o.tk === undefined ? 0.5 : o.tk);
      var list = o.p.map(function (p) { return [p[0], p[1], Math.max(0.02, p[2] * t), p[3] || 0]; }), most = 0;
      list.forEach(function (p) { most = Math.max(most, p[2]); });
      var x = blank(Math.min(o.max || 3, most * 1.02), sr);
      ring(x, sr, f, list, 1);
      if (o.beat) ring(x, sr, f * (1 + o.beat[0] / 1000), list.slice(0, o.beat[2] || 2), o.beat[1]);
      unit(x, 0.8);
      (o.hit || []).forEach(function (h) { puff(x, sr, r, { kind: h[3] || 'bp', f: h[1], q: h[4] || 0.8, t: h[2], g: h[0] }); });
      if (o.dirt) drive(unit(x, 1), o.dirt);
      tail(x, sr, Math.min(0.2, x.length / sr * 0.25));
      return { sr: sr, ch: [x], loop: null };
    }

    /* the electric piano: a tine struck next to a pickup.  Two sines that
       bend each other, the bright one gone in a blink */
    function tines(o, f, seed) {
      var sr = 32000, T = 2.9 * Math.pow(220 / f, 0.55), N = Math.round(Math.min(2.8, T) * sr), x = new Float32Array(N), w = TAU * f / sr;
      var R = Math.max(3, Math.min(14, Math.floor(9500 / f))), I = o.bark * Math.pow(220 / f, 0.35), r = dice(seed);
      for (var i = 0; i < N; i++) {
        var t = i / sr, p = w * i;
        x[i] = Math.sin(p + I * (0.25 + 0.75 * Math.exp(-t * 2.6)) * Math.sin(p * 1.0012 + 0.3)) * Math.exp(-t * 6.9 / T) +
          o.tine * Math.sin(p + 0.7 * Math.exp(-t * 16) * Math.sin(R * p)) * Math.exp(-t * 9);
      }
      puff(x, sr, r, { f: 900, q: 0.7, t: 0.03, g: 0.10 });
      for (i = 0; i < 40; i++) x[i] *= i / 40;
      return { sr: sr, ch: [tail(x, sr, 0.25)], loop: null };
    }

    /* the piano: hammered strings whose overtones run a little sharp, in
       pairs, falling fast and then slowly */
    function hammers(o, f, seed) {
      f *= Math.pow(2, -o.det / 2400);
      var sr = 32000, T = 5.2 * Math.pow(262 / f, 0.5), x = blank(Math.min(2.7, T * 0.8), sr), r = dice(seed), B = 0.00035 * Math.pow(f / 262, 1.1), list = [],
        two = [];
      for (var n = 1; n <= 26 && n * f < 11000; n++) {
        var a = Math.abs(Math.sin(n * Math.PI / 8.3)) * Math.pow(n, -(o.sl || 1.05)) * Math.exp(-n * f / (o.fc || 4600)), t = T / (1 + 0.24 * (n - 1)),
          q = n * Math.sqrt(1 + B * n * n), ph = n * n * 1.3;
        list.push([q, a * 0.72, t * 0.3, ph], [q, a * 0.34, t, ph]);
        if (n < 11) two.push([q * (1 + o.det / 1731), a * (o.pair || 0.4), t * 0.8, ph + 0.4]);
      }
      ring(x, sr, f, list, 1); ring(x, sr, f, two, 1);
      unit(x, 0.8);
      puff(x, sr, r, { kind: 'lp', f: 900, t: 0.045, g: 0.16 });
      puff(x, sr, r, { f: 2600, t: 0.012, g: 0.07 });
      for (var i = 0; i < 30; i++) x[i] *= i / 30;
      return { sr: sr, ch: [tail(x, sr, 0.3)], loop: null };
    }

    /* a pulse whose width breathes: the sound of an old synthesiser */
    function pulse(o, f, seed) {
      var sr = 32000, cyc = Math.max(6, Math.round(f * 2)), Ls = Math.round(cyc * sr / f), As = Math.round(0.25 * sr), N = As + Ls, x = new Float32Array(N),
        r = dice(seed);
      var t = saw(f, sr, o.fc), i;               // two saws, one behind the other, make a pulse
      var per = sr / Ls, a = TAU * Math.max(1, Math.round(o.rate / per)) / Ls, vw = TAU * Math.max(1, Math.round((o.vib ? o.vib[0] : 5) / per)) / Ls;
      var dep = o.vib ? f * (Math.pow(2, o.vib[1] / 1200) - 1) / (vw * sr) : 0, voices = o.n || 2;
      for (var v = 0; v < voices; v++) {
        var inc = (cyc + (v ? 1 : 0)) / Ls, th = r() * TAU, ph = v * 0.37;
        for (i = 0; i < N; i++) {
          var w = o.w + o.depth * Math.sin(a * i + th), p = 100 + ph + inc * i + dep * Math.min(1, Math.max(0, i / As * 1.6 - 0.6)) * Math.sin(vw * (i - As)),
            q = p + w;
          p = (p - (p | 0)) * 2048; q = (q - (q | 0)) * 2048;
          var j = p | 0, m = q | 0;
          x[i] += t[j] + (t[j + 1] - t[j]) * (p - j) - t[m] - (t[m + 1] - t[m]) * (q - m);
        }
      }
      unit(x, 0.8);
      for (i = 0; i < 60; i++) x[i] *= i / 60;
      return { sr: sr, ch: [x], loop: [As, As + Ls] };
    }
    function saw(f, sr, fc) {
      var N = 2048, t = new Float32Array(N + 1), K = Math.floor(Math.min(sr * 0.46, 13000) / f);
      for (var k = 1; k <= K; k++) {
        var a = 1 / k / (1 + Math.pow(k * f / fc, 3)), w = TAU * k / N, c = 2 * Math.cos(w), y1 = 0, y2 = -Math.sin(w) * a;
        for (var i = 0; i < N; i++) { t[i] += y1; var y = c * y1 - y2; y2 = y1; y1 = y; }
      }
      t[N] = t[0];
      return t;
    }

    // --------------------------------------------------------- throats
    /* A buzz and a breath through a moving mouth: cats, crowds, ghosts.
       Paths are [[place 0..1, value, ...], ...]:
         dur   f0 (Hz)   F (three or four formants, Hz)   env (level)
         breath 0..1   rough [per second, depth]   vib [per second, cents] */
    function along(list, t, i) {
      for (var j = 1; j < list.length; j++) if (t <= list[j][0]) {
        var a = list[j - 1], b = list[j];
        return a[i] + (b[i] - a[i]) * (t - a[0]) / Math.max(1e-6, b[0] - a[0]);
      }
      return list[list.length - 1][i];
    }
    function throat(o, r, sr) {
      var N = Math.round(o.dur * sr), x = new Float32Array(N), nf = o.F[0].length - 1, G = o.g || [1, 0.62, 0.34, 0.2], W = o.bw || [90, 120, 190, 260];
      var st = [], ph = r(), hold = 24, inc = 0, tilt = 0, e = 0, br = o.breath || 0, kT = 1 - Math.exp(-TAU * (o.tilt || 1500) / sr), jit = 0;
      for (var q = 0; q < nf; q++) st.push([0, 0, 0, 0, 0]);
      for (var i = 0; i < N; i++) {
        var t = i / N;
        if (i % hold === 0) {
          jit += (r() - 0.5) * 0.02; jit *= 0.9;
          inc = along(o.f0, t, 1) * (o.k || 1) * (1 + jit * (o.jitter === undefined ? 1 : o.jitter)) / sr;
          if (o.vib) inc *= Math.pow(2, o.vib[1] / 1200 * Math.sin(TAU * o.vib[0] * i / sr));
          e = along(o.env, t, 1);
          if (o.rough) e *= 1 - o.rough[1] * (0.5 + 0.5 * Math.sin(TAU * o.rough[0] * i / sr + 3 * jit));
          for (q = 0; q < nf; q++) {
            var F = along(o.F, t, q + 1) * (o.size || 1), g = Math.tan(Math.PI * Math.min(0.45, F / sr)), k = W[q] / F, a1 = 1 / (1 + g * (g + k));
            st[q][2] = a1; st[q][3] = g * a1; st[q][4] = k;
          }
        }
        ph += inc; if (ph >= 1) ph -= 1;
        var s = 2 * ph - 1;                                  // a saw, its corner rounded off
        if (ph < inc) { var u = ph / inc; s -= u + u - u * u - 1; } else if (ph > 1 - inc) { u = (ph - 1) / inc; s -= u * u + u + u + 1; }
        tilt += (s - tilt) * kT;
        var src = tilt * (1 - br) + (r() * 2 - 1) * br * 0.5, y = 0;
        for (q = 0; q < nf; q++) {
          var S = st[q], v3 = src - S[1], v1 = S[2] * S[0] + S[3] * v3, v2 = S[1] + S[3] * S[0] + S[3] * (S[3] / S[2]) * v3;
          S[0] = 2 * v1 - S[0]; S[1] = 2 * v2 - S[1];
          y += v1 * S[4] * G[q] * (q & 1 ? -1 : 1);
        }
        x[i] = y * e;
      }
      return x;
    }
    /* many of them at once: a few throats copied about at other pitches,
       other moments, other places.  ``around`` wraps the ends (for loops) */
    function many(o, r, sr) {
      var N = Math.round(o.dur * sr), L = new Float32Array(N), R = new Float32Array(N), kinds = [];
      for (var i = 0; i < o.kinds; i++) kinds.push(unit(throat(o.voice(r, i), r, sr), 1));
      for (i = 0; i < o.n; i++) {
        var src = kinds[i % kinds.length], k = Math.pow(2, (r() - 0.5) * (o.spread || 0.5)), at = Math.floor(o.when(r, i) * sr), g = (0.35 + 0.65 * r()) * (o.far || 1),
          pan = r(), n = Math.floor(src.length / k);
        var gl = g * Math.cos(pan * 1.57), gr = g * Math.sin(pan * 1.57);
        for (var j = 0; j < n; j++) {
          var p = j * k, a = p | 0, y = src[a] + ((src[a + 1] || 0) - src[a]) * (p - a), d = at + j;
          if (d >= N) { if (!o.around) break; d %= N; }
          L[d] += y * gl; R[d] += y * gr;
        }
      }
      return [L, R];
    }
    /* hands: a clap is a burst of noise a hundredth of a second long */
    function hands(ch, sr, r, n, when, k, around) {
      var kinds = [], N = ch[0].length;
      for (var i = 0; i < 9; i++) kinds.push(unit(shape(sift(hiss(Math.round(0.03 * sr), r), sr, 'bp', 900 + 1500 * r(), 1.1 + r()), sr, 0.0006, 0.014 + 0.016 * r()),
        1));
      for (i = 0; i < n; i++) {
        var c = kinds[Math.floor(r() * 9)], at = Math.floor(when(r, i) * sr), g = (0.25 + 0.75 * r() * r()) * k, pan = r(), gl = g * Math.cos(pan * 1.57),
          gr = g * Math.sin(pan * 1.57);
        for (var j = 0; j < c.length; j++) { var d = at + j; if (d >= N) { if (!around) break; d -= N; } ch[0][d] += c[j] * gl; ch[1][d] += c[j] * gr; }
      }
      return ch;
    }

    // ----------------------------------------------------- the instruments
    /* how the harmonics of a thing fall away, and where its body lifts them */
    function fall(p, fc, n) { return function (k, F) { return Math.pow(k, -p) / (1 + Math.pow(F / fc, n || 2)); }; }
    function body(p, floor, bumps, fc, n) {
      return function (k, F) {
        var a = floor;
        for (var i = 0; i < bumps.length; i++) { var d = (F - bumps[i][1]) / bumps[i][2]; a += bumps[i][0] / (1 + d * d); }
        return Math.pow(k, -p) * a / (1 + Math.pow(F / fc, n || 2));
      };
    }
    function square(duty) { return function (k, F) { return Math.sin(Math.PI * k * duty) / k / (1 + Math.pow(F / 9000, 4)); }; }
    function steps() {                       // the stepped triangle of an 8-bit console
      var t = new Float32Array(2049);
      for (var i = 0; i <= 2048; i++) { var u = Math.floor((i % 2048) / 64) / 32, a = u < 0.5 ? u * 4 - 1 : 3 - u * 4; t[i] = Math.round((a + 1) * 7.5) / 7.5 - 1; }
      return t;
    }
    /* def(name, how it is made, [lowest zone, highest, semitones apart],
           [seconds of attack, of release], what it is made from, trim) */
    function def(name, make, z, env, o, trim) {
      if (V[name]) twice.push(name);
      V[name] = { make: make, lo: z[0], hi: z[1], z: z[2], a: env[0], rel: env[1], ring: env[1] < 0, hold: make === wave || make === pulse, o: o, trim: trim || 1 };
    }

    // keys
    def('epiano', tines, [40, 88, 6], [0, 0.16], { bark: 1.25, tine: 0.30 });
    def('piano', hammers, [36, 92, 5], [0, 0.12], { det: 0.5 });
    def('honky', hammers, [40, 90, 5], [0, 0.10], { det: 11, pair: 0.9, fc: 6200, sl: 0.9 });
    def('toypiano', struck, [60, 96, 6], [0, -1], { at: 523, p: [[1, 1, 0.9], [2.02, 0.10, 0.6], [2.74, 0.22, 0.34], [5.25, 0.28, 0.2], [8.6, 0.10, 0.09]],
      hit: [[0.30, 3600, 0.010], [0.16, 1100, 0.02]] });
    def('clav', string, [36, 84, 6], [0, 0.03], { t: 1.0, th: 0.36, p: 0.09, sl: 0.55, fc: 5200, pick: [0.10, 2600, 0.012], body: [[850, 1.3, 5], [2300, 1.2, 3]],
      hp: 130 });
    def('harpsichord', string, [36, 88, 6], [0, 0.07], { t: 1.7, th: 0.75, p: 0.11, sl: 0.45, fc: 8000, set: [0, 1.5, 2], oct: 1, second: 0.45,
      pick: [0.07, 4200, 0.010], hp: 120 });
    def('organ', wave, [36, 96, 6], [0.004, 0.05], { sub: 1, L: 1.5, A: 0.12, h: [0.55, 1, 0.42, 0.62, 0, 0.26, 0, 0.30, 0, 0.06, 0, 0.08, 0, 0, 0, 0.12], n: 2,
      mix: [1, 0.8], wide: 0.7, vib: [6.6, 9, 0], am: [6.6, 0.22], on: 0.002, air: [0.004, 2600, 0.8, 9] });
    def('pipes', wave, [36, 96, 6], [0.03, 0.28], { sr: 24000, L: 1.8, A: 0.2, set: [0, 1200, 1902, 2400, -3], mix: [1, 0.55, 0.16, 0.24, 0.3], n: 5, wide: 0.7,
      h: [1, 0.42, 0.2, 0.1, 0.06, 0.03], air: [0.012, 3, 1.2, 3], on: 0.02 });
    def('calliope', wave, [48, 96, 6], [0.008, 0.06], { L: 1.5, A: 0.18, h: [1, 0.30, 0.20, 0.07, 0.05, 0.02], n: 2, det: 5, wide: 0.3, vib: [6.8, 15, 0],
      am: [6.8, 0.16], air: [0.035, 2.4, 1.2, 5], scoop: [70, 0.05], on: 0.004 });
    def('accordion', wave, [43, 91, 5], [0.03, 0.07], { L: 2, A: 0.2, set: [-15, 0, 14], mix: [0.7, 1, 0.7], n: 3, wide: 0.45, h: function (k, F) {
      return Math.pow(k, -0.6) * (k & 1 ? 1 : 0.72) / (1 + Math.pow(F / 2700, 2.6));
    }, on: 0.012, open: [0.35, 1, 0.12] });
    def('melodica', wave, [53, 91, 5], [0.025, 0.07], { L: 2, A: 0.3, h: function (k, F) {
      return Math.pow(k, -0.7) * (k & 1 ? 1 : 0.6) / (1 + Math.pow(F / 2300, 2.8));
    }, vib: [5.2, 7, 0.18], am: [5.2, 0.14], on: 0.010, open: [0.3, 1, 0.1], air: [0.006, 2600, 0.7] });
    def('harmonica', wave, [55, 93, 5], [0.025, 0.08], { L: 2, A: 0.3, set: [0, 3], mix: [1, 0.5], n: 2, wide: 0.15,
      h: body(0.55, 0.45, [[1, 720, 330], [0.9, 1900, 600]], 4200, 3), vib: [5.4, 9, 0.14], am: [5.4, 0.26], scoop: [-70, 0.08], on: 0.012, open: [0.3, 1, 0.12],
      air: [0.012, 2600, 0.6] });

    // struck
    def('musicbox', struck, [60, 100, 6], [0, -1], { at: 1046, p: [[1, 1, 1.7], [2.003, 0.12, 0.9], [3.01, 0.05, 0.5], [6.27, 0.24, 0.28], [9.1, 0.05, 0.1]],
      hit: [[0.10, 5200, 0.006]], beat: [0.9, 0.25] });
    def('celesta', struck, [55, 100, 6], [0, -1], { at: 784, p: [[1, 1, 1.5], [2.0, 0.09, 0.9], [3.96, 0.24, 0.42], [7.9, 0.05, 0.14]], hit: [[0.12, 700, 0.022]],
      beat: [0.7, 0.2] });
    def('glock', struck, [67, 105, 6], [0, -1], { at: 1568, p: [[1, 1, 1.9], [2.756, 0.34, 0.7], [5.404, 0.16, 0.3], [8.93, 0.05, 0.12]], hit: [[0.12, 6500, 0.008]] });
    def('vibes', struck, [48, 92, 6], [0, 0.25], { at: 349, p: [[1, 1, 3.4], [3.98, 0.20, 0.9], [10.1, 0.05, 0.12]], hit: [[0.10, 520, 0.03]], max: 2.8 });
    def('marimba', struck, [43, 92, 6], [0, -1], { at: 262, p: [[1, 1, 0.85], [3.92, 0.26, 0.17], [9.3, 0.10, 0.06]], tk: 0.62,
      hit: [[0.22, 480, 0.04, 'lp'], [0.06, 2400, 0.008]] });
    def('xylo', struck, [60, 100, 6], [0, -1], { at: 784, p: [[1, 1, 0.34], [3.0, 0.42, 0.12], [6.1, 0.18, 0.05]], hit: [[0.20, 2600, 0.008], [0.12, 900, 0.02]] });
    def('kalimba', struck, [52, 91, 6], [0, -1], { at: 392, p: [[1, 1, 1.15], [2.01, 0.10, 0.5], [3.02, 0.05, 0.3], [5.43, 0.15, 0.13], [11.2, 0.05, 0.04]],
      hit: [[0.16, 380, 0.035, 'lp'], [0.07, 2900, 0.008]] });
    def('steeldrum', struck, [52, 91, 5], [0, -1], { at: 392, p: [[1, 0.9, 0.95], [2.004, 0.75, 0.62, 0.9], [3.01, 0.24, 0.34], [4.03, 0.20, 0.24], [5.9, 0.08, 0.12],
      [7.6, 0.05, 0.08]], beat: [3.4, 0.35, 3], hit: [[0.16, 900, 0.02], [0.05, 3600, 0.01]] });
    def('bell', struck, [48, 84, 6], [0, -1], { at: 392, p: [[0.5, 0.35, 4.5], [1, 0.6, 3.4], [1.19, 0.42, 2.8], [1.5, 0.22, 2.0], [2, 0.75, 2.4], [2.51, 0.2, 1.2],
      [3.01, 0.22, 1.0], [4.17, 0.16, 0.6], [5.43, 0.10, 0.4]], beat: [1.6, 0.3, 4], hit: [[0.12, 3200, 0.012]], max: 3.4 });

    def('timp', struck, [36, 62, 5], [0, -1], { at: 110, p: [[1, 1, 1.5], [1.504, 0.7, 1.1], [1.742, 0.3, 0.5], [2, 0.5, 0.9], [2.245, 0.2, 0.5], [2.494, 0.2, 0.5]],
      hit: [[0.7, 320, 0.06, 'lp'], [0.12, 1500, 0.012]], dirt: 1.2 });

    // plucked
    def('pluck', string, [40, 91, 6], [0, 0.10], { t: 1.8, th: 0.40, p: 0.18, sl: 0.9, fc: 5200, pick: [0.05, 3000] });
    def('nylon', string, [40, 88, 6], [0, 0.10], { t: 2.3, th: 0.17, p: 0.27, sl: 1.15, fc: 3000, pick: [0.07, 1500, 0.02],
      body: [[108, 2.5, 3], [215, 3, 4], [440, 2, 2]] });
    def('steel', string, [40, 88, 6], [0, 0.10], { t: 3.0, th: 0.62, p: 0.15, sl: 0.85, fc: 6000, set: [0, 1.2], second: 0.35, pick: [0.07, 3600, 0.016],
      body: [[115, 2.5, 3], [230, 2.5, 3], [2900, 1, 2]] });
    def('twang', string, [40, 88, 6], [0, 0.09], { t: 3.0, th: 0.95, p: 0.10, sl: 0.75, fc: 4600, pick: [0.10, 2400, 0.014], body: [[2300, 1.1, 5], [160, 1, 2]],
      dirt: 1.3 });
    def('mute', string, [40, 84, 6], [0, 0.04], { t: 0.30, th: 0.08, p: 0.13, sl: 0.8, fc: 4400, pick: [0.16, 2300, 0.014], body: [[900, 1.2, 3]] });
    def('banjo', string, [48, 91, 6], [0, 0.10], { t: 0.85, th: 0.26, p: 0.11, sl: 0.55, fc: 6000, pick: [0.14, 2700, 0.012],
      body: [[430, 2.2, 5], [930, 2, 5], [2200, 1.4, 2]], hp: 190 });
    def('mandolin', string, [55, 95, 5], [0, 0.10], { t: 1.1, th: 0.34, p: 0.13, sl: 0.7, fc: 6200, set: [-3.5, 3.5], lag: 0.003, second: 0.9,
      pick: [0.10, 3300, 0.012], body: [[390, 2, 4], [1150, 1.6, 3]] });
    def('uke', string, [55, 91, 6], [0, 0.10], { t: 0.85, th: 0.14, p: 0.28, sl: 1.1, fc: 3200, pick: [0.10, 1700, 0.018], body: [[420, 2, 5], [820, 2, 3]] });
    def('harp', string, [36, 98, 6], [0, -1], { t: 2.6, th: 0.32, p: 0.40, sl: 1.25, fc: 3600, pick: [0.04, 1100, 0.03], body: [[190, 1.5, 2]] });
    def('koto', string, [48, 91, 6], [0, -1], { t: 1.9, th: 0.50, p: 0.10, sl: 0.85, fc: 5000, pick: [0.13, 3000, 0.014], body: [[270, 2, 4], [560, 2, 3]] });
    def('oud', string, [40, 84, 6], [0, 0.12], { t: 1.2, th: 0.18, p: 0.15, sl: 0.95, fc: 3400, set: [-2.5, 2.5], second: 0.8, lag: 0.004, pick: [0.12, 1500, 0.02],
      body: [[165, 2, 4], [330, 2, 4], [700, 1.5, 2]] });
    def('lute', string, [43, 88, 6], [0, -1], { t: 1.5, th: 0.26, p: 0.22, sl: 1.05, fc: 4000, set: [0, 2], second: 0.6, pick: [0.06, 2200, 0.016],
      body: [[250, 2, 3], [600, 2, 2]] });
    def('sitar', string, [45, 88, 6], [0, -1], { t: 2.8, th: 1.3, p: 0.08, sl: 0.7, fc: 5200, buzz: 0.10, kin: [1, 1.5, 2], pick: [0.12, 3400, 0.012],
      body: [[620, 1.5, 3], [1700, 1.2, 4]], hp: 110 });
    def('pizz', string, [36, 91, 6], [0, -1], { t: 0.55, th: 0.08, p: 0.30, sl: 1.1, fc: 2800, tk: 0.35, set: [-4, 4], second: 0.9, pick: [0.12, 900, 0.018],
      body: [[280, 2.2, 5], [480, 2, 4]] });

    // bowed, sung and held
    def('strings', wave, [40, 93, 5], [0.10, 0.26], { sr: 24000, L: 2.0, A: 0.3, n: 6, det: 9, wide: 0.9, vib: [5.6, 11, 0.1],
      h: body(0.95, 0.35, [[0.8, 330, 160], [0.7, 720, 300], [0.6, 1250, 420], [0.35, 2700, 700]], 4300, 2.4), air: [0.012, 3600, 0.5], on: 0.02 });
    def('spic', wave, [43, 93, 5], [0.004, 0.07], { L: 0.6, A: 0.2, n: 4, det: 8, wide: 0.7,
      h: body(0.8, 0.4, [[0.9, 350, 170], [0.8, 760, 320], [0.6, 2600, 800]], 5000, 2.4), air: [0.02, 2600, 0.5, 4], open: [1, 0.35, 0.18], on: 0.004 });
    def('violin', wave, [55, 96, 4], [0.03, 0.10], { L: 1.9, A: 0.42, vib: [5.8, 17, 0.16], am: [5.8, 0.10], scoop: [-45, 0.05],
      h: body(0.75, 0.30, [[0.9, 290, 60], [1.0, 470, 110], [0.8, 720, 200], [0.9, 1150, 300], [0.8, 2800, 700]], 5200, 3), air: [0.016, 3000, 0.5, 2],
      open: [0.3, 1, 0.12], on: 0.010 });
    def('fiddle', wave, [55, 96, 4], [0.012, 0.06], { L: 1.6, A: 0.42, vib: [5.6, 9, 0.24], scoop: [-30, 0.035],
      h: body(0.62, 0.30, [[0.8, 290, 60], [1.0, 480, 110], [0.9, 1200, 340], [1.0, 2900, 800]], 6000, 3), air: [0.024, 2800, 0.5, 4], open: [0.45, 1, 0.07],
      on: 0.006 });
    def('cello', wave, [36, 76, 4], [0.05, 0.16], { L: 2.0, A: 0.42, vib: [5.2, 15, 0.16], am: [5.2, 0.08],
      h: body(0.8, 0.35, [[1.0, 180, 60], [0.9, 360, 120], [0.7, 640, 200], [0.6, 1500, 500]], 3000, 2.6), air: [0.012, 1900, 0.5, 2], open: [0.3, 1, 0.14],
      on: 0.014 });
    def('erhu', wave, [55, 91, 4], [0.03, 0.10], { L: 1.7, A: 0.42, vib: [5.9, 24, 0.12], scoop: [-90, 0.07],
      h: body(0.6, 0.25, [[1.0, 640, 160], [0.9, 1300, 300], [0.6, 2700, 500]], 4200, 3), air: [0.014, 2600, 0.6, 2], on: 0.012 });
    def('hurdy', wave, [48, 88, 5], [0.02, 0.08], { L: 1.8, A: 0.3, n: 2, set: [0, 5],
      h: body(0.45, 0.4, [[0.9, 520, 200], [1.0, 1500, 400], [0.8, 2900, 700]], 5000, 3), am: [7.5, 0.24], air: [0.018, 2400, 0.6], on: 0.010 });
    def('pad', wave, [36, 88, 7], [0.32, 0.85], { sr: 22050, L: 2.6, A: 0.4, n: 5, det: 11, wide: 1, am: [0.6, 0.35], h: fall(1.25, 1300, 2.2), on: 0.03 });
    def('warm', wave, [36, 88, 7], [0.24, 0.7], { sr: 22050, L: 2.6, A: 0.4, n: 4, det: 9, wide: 0.9, am: [0.5, 0.3], h: function (k, F) {
      return (k & 1 ? 1 : 0.5) * Math.pow(k, -1.7) / (1 + Math.pow(F / 1500, 3));
    }, on: 0.03 });
    def('halo', wave, [48, 96, 7], [0.18, 1.1], { sr: 24000, L: 2.6, A: 0.4, n: 4, det: 6, wide: 1, am: [0.9, 0.45], h: [1, 0.10, 0.34, 0, 0.12, 0, 0.05, 0, 0.03],
      air: [0.01, 5200, 0.6], on: 0.03 });
    def('choir', wave, [43, 86, 4], [0.14, 0.38], { sr: 24000, L: 2.2, A: 0.4, n: 6, det: 13, wide: 0.9, vib: [5.1, 21, 0.1],
      h: body(1.0, 0.03, [[1, 780, 110], [0.7, 1180, 130], [0.30, 2850, 220], [0.18, 3700, 300], [0.6, 260, 160]], 5200, 4), air: [0.012, 2600, 0.6], on: 0.03 });
    def('ooh', wave, [43, 86, 4], [0.14, 0.40], { sr: 22050, L: 2.2, A: 0.4, n: 5, det: 12, wide: 0.9, vib: [5.0, 18, 0.1],
      h: body(1.1, 0.02, [[1, 360, 90], [0.5, 760, 110], [0.05, 2500, 250]], 3600, 4), air: [0.010, 900, 0.8], on: 0.03 });

    // blown
    def('flute', wave, [55, 98, 5], [0.03, 0.09], { L: 2, A: 0.45, h: function (k, F) {
      return [0, 1, 0.42, 0.20, 0.07, 0.035, 0.015][k] / (1 + Math.pow(F / 4200, 3)) || 0;
    }, vib: [5.1, 13, 0.22], am: [5.1, 0.16], air: [0.030, 2.2, 0.9, 3], on: 0.012, open: [0.4, 1, 0.1] });
    def('recorder', wave, [60, 98, 5], [0.012, 0.05], { L: 1.8, A: 0.35, h: [1, 0.10, 0.27, 0.04, 0.06, 0.01], vib: [4.8, 6, 0.24], am: [4.8, 0.08],
      air: [0.018, 3, 1.2, 6], on: 0.006 });
    def('tinwhistle', wave, [67, 100, 5], [0.008, 0.045], { L: 1.6, A: 0.35, h: [1, 0.50, 0.15, 0.08, 0.02], vib: [5.4, 9, 0.24], air: [0.026, 2.5, 1, 5], on: 0.004 });
    def('shaku', wave, [55, 91, 4], [0.04, 0.12], { L: 2, A: 0.5, h: [1, 0.46, 0.16, 0.12, 0.05, 0.03], vib: [4.7, 26, 0.3], am: [4.7, 0.22], scoop: [-110, 0.12],
      air: [0.085, 2.0, 0.8, 4], on: 0.014 });
    def('ney', wave, [52, 88, 4], [0.05, 0.12], { L: 2, A: 0.45, h: [0.8, 1, 0.42, 0.26, 0.12, 0.08, 0.04], vib: [5.0, 20, 0.22], scoop: [-70, 0.10],
      air: [0.075, 1.6, 0.7, 2.5], on: 0.018 });
    def('panpipe', wave, [57, 96, 5], [0.02, 0.09], { L: 1.6, A: 0.3, h: [1, 0.05, 0.22, 0.02, 0.05], vib: [5.0, 9, 0.2], am: [5, 0.12], air: [0.090, 2, 0.8, 5],
      on: 0.008 });
    def('clarinet', wave, [50, 94, 5], [0.022, 0.07], { L: 1.8, A: 0.35, h: function (k, F) {
      return (k & 1 ? [1, 0.68, 0.44, 0.22, 0.17, 0.09, 0.06][k >> 1] || 0.03 : Math.min(0.12, 0.018 * k)) / (1 + Math.pow(F / 3800, 3));
    }, vib: [4.8, 4, 0.25], air: [0.006, 2400, 0.7, 3], open: [0.25, 1, 0.09], on: 0.010 });
    def('shawm', wave, [53, 91, 5], [0.018, 0.06], { L: 1.8, A: 0.35, h: body(0.35, 0.12, [[1, 1150, 260], [0.55, 2700, 450], [0.35, 520, 200]], 5000, 4),
      vib: [5.6, 12, 0.18], am: [5.6, 0.10], scoop: [-35, 0.05], on: 0.008 });
    def('bassoon', wave, [34, 74, 5], [0.018, 0.07], { L: 1.8, A: 0.3, sr: 22050, h: body(0.55, 0.12, [[1, 460, 130], [0.5, 1150, 260], [0.3, 180, 90]], 2600, 3),
      vib: [4.9, 6, 0.24], open: [0.4, 1, 0.08], on: 0.008 });
    def('trumpet', wave, [52, 91, 4], [0.014, 0.07], { L: 1.9, A: 0.4, h: fall(0.22, 1850, 2.8), dark: fall(1.1, 900, 2), open: [0.15, 1, 0.08], vib: [5.3, 11, 0.24],
      scoop: [-30, 0.04], on: 0.010 });
    def('mutet', wave, [55, 91, 4], [0.012, 0.06], { L: 1.9, A: 0.4, h: body(0.2, 0.10, [[1, 1900, 420], [0.5, 3300, 600], [0.25, 700, 300]], 5200, 4),
      open: [0.3, 1, 0.08], vib: [5.2, 12, 0.22], scoop: [-45, 0.06], on: 0.008 });
    def('horn', wave, [40, 82, 5], [0.035, 0.16], { L: 2, A: 0.4, n: 2, det: 4, wide: 0.3, h: fall(0.35, 720, 2.7), dark: fall(1.2, 420, 2), open: [0.25, 1, 0.13],
      vib: [4.8, 4, 0.2], on: 0.016 });
    def('brass', wave, [43, 88, 5], [0.012, 0.09], { L: 1.9, A: 0.35, n: 4, det: 9, wide: 0.6, h: fall(0.34, 1650, 2.6), dark: fall(1.2, 700, 2), open: [0.05, 1, 0.09],
      vib: [5.2, 6, 0.2], scoop: [-40, 0.05], on: 0.010 });
    def('bone', wave, [38, 74, 5], [0.018, 0.08], { L: 1.9, A: 0.35, h: fall(0.3, 1050, 2.6), dark: fall(1.2, 500, 2), open: [0.12, 1, 0.09], vib: [5, 7, 0.22],
      scoop: [-60, 0.07], on: 0.012 });
    def('tuba', wave, [26, 58, 4], [0.016, 0.08], { sr: 22050, L: 1.8, A: 0.3, h: fall(0.32, 430, 2.4), dark: fall(1.3, 220, 2), open: [0.2, 1, 0.07], on: 0.012 });
    def('whistle', wave, [64, 98, 5], [0.03, 0.08], { L: 1.8, A: 0.4, h: [1, 0.035, 0.012], vib: [5.7, 22, 0.16], am: [5.7, 0.10], scoop: [-90, 0.06],
      air: [0.045, 1, 5, 2], on: 0.014 });

    // the machines
    def('square', pulse, [40, 96, 6], [0.004, 0.08], { w: 0.5, depth: 0.30, rate: 0.9, fc: 4200, vib: [5.4, 9], n: 2 });
    def('pulse', wave, [40, 98, 6], [0.002, 0.04], { L: 1.4, A: 0.35, h: square(0.25), vib: [5.6, 11, 0.24], on: 0.0015 });
    def('chip', wave, [40, 98, 6], [0.002, 0.03], { L: 1.4, A: 0.3, h: square(0.125), on: 0.0015 });
    def('chipsq', wave, [40, 98, 6], [0.002, 0.04], { L: 1.4, A: 0.35, h: square(0.5), vib: [5.6, 9, 0.26], on: 0.0015 });
    def('chiptri', wave, [28, 76, 6], [0.002, 0.03], { sr: 44100, L: 1.0, A: 0.05, table: steps, on: 0.0015 });
    def('saw', wave, [40, 96, 6], [0.005, 0.09], { L: 2, A: 0.35, n: 2, det: 6, wide: 0.25, h: fall(1.0, 4600, 2.4), open: [0.45, 1, 0.16], vib: [5.3, 11, 0.26],
      on: 0.004 });
    def('supersaw', wave, [40, 93, 6], [0.012, 0.22], { L: 1.8, A: 0.2, set: [-19, -11, -4, 0, 4, 11, 18], mix: [0.55, 0.65, 0.8, 1, 0.8, 0.65, 0.55], n: 7, wide: 1,
      h: fall(1.0, 5200, 2.6), on: 0.006 });
    def('theremin', wave, [52, 91, 5], [0.06, 0.16], { L: 2, A: 0.4, h: [1, 0.34, 0.12, 0.05, 0.02], vib: [6.1, 34, 0.08], am: [6.1, 0.14], on: 0.02 });
    def('fm', tines, [40, 91, 6], [0, 0.14], { bark: 2.6, tine: 0.7 });

    // down below
    def('finger', string, [26, 62, 5], [0, 0.06], { sr: 32000, t: 1.7, tk: 0.3, th: 0.10, p: 0.21, sl: 0.95, fc: 2300, max: 2.4, pick: [0.06, 1100, 0.02],
      body: [[110, 1, 2], [750, 1, 3]], dirt: 1.2 });
    def('slap', string, [26, 62, 5], [0, 0.05], { t: 1.7, tk: 0.3, th: 0.45, p: 0.07, sl: 0.7, fc: 5200, max: 2.2, pick: [0.34, 2700, 0.014],
      body: [[95, 0.9, 4], [600, 0.8, -6], [2600, 1, 4]], dirt: 1.5 });
    def('upright', string, [26, 62, 5], [0, 0.10], { sr: 32000, t: 0.95, tk: 0.25, th: 0.07, p: 0.27, sl: 1.15, fc: 1500, max: 1.9, pick: [0.10, 620, 0.035],
      thump: [92, 0.07, 0.35], body: [[105, 1.6, 4], [210, 2, 3], [820, 1.2, 2]] });
    def('sub', wave, [26, 62, 6], [0.006, 0.06], { sr: 22050, L: 1.2, A: 0.1, h: [1, 0.36, 0.17, 0.08, 0.05, 0.03], open: [1, 0.5, 0.2], on: 0.004 });
    def('synthbass', wave, [26, 62, 6], [0.002, 0.04], { sr: 32000, L: 1.6, A: 0.5, n: 2, det: 5, sub: 1, h: function (k, F) {
      return (k & 1 ? (k === 1 ? 0.8 : 0.10 / k) : 2 / k) / (1 + Math.pow(F / 2600, 3));
    }, shut: 330, open: [1, 0.16, 0.30], on: 0.002 });
    def('reese', wave, [26, 62, 6], [0.012, 0.08], { sr: 32000, L: 3, A: 0.1, set: [-16, 0, 15], mix: [0.8, 1, 0.8], n: 3, wide: 0.2, h: fall(1.0, 520, 1.9),
      on: 0.008 });
    def('bass808', function (o, f, seed) {
      var sr = 22050, x = blank(1.5, sr);
      void seed;
      skin(x, sr, f * 2.2, f, 0.018, 1.9, 1);
      return { sr: sr, ch: [tail(drive(x, 2.8), sr, 0.2)], loop: null };
    }, [26, 62, 6], [0, 0.07], {});

    // ------------------------------------------------------------ the drums
    /* shot(name, how many versions, fn(r, version, sr) -> samples or [L, R]) */
    function shot(name, n, make, sr) {
      if (V[name]) twice.push(name);
      V[name] = { shot: true, n: n, sr: sr || 44100, make: make, lo: 0, hi: n - 1, z: 1, a: 0, rel: -1, ring: true, trim: 1 };
    }
    /* six square waves that agree on nothing: the inside of a cymbal */
    function metal(n, sr, k) {
      var x = new Float32Array(n), F = [205.3, 304.4, 369.6, 522.7, 540, 800];
      for (var j = 0; j < 6; j++) for (var i = 0, p = j * 0.17, d = F[j] * k / sr; i < n; i++) { p += d; if (p >= 1) p -= 1; x[i] += p < 0.5 ? 0.17 : -0.17; }
      return x;
    }
    /* a plate of brass: a crowd of partials between lo and hi, the high ones shortest */
    function plate(dst, sr, r, n, lo, hi, t, k, slope) {
      var list = [];
      for (var i = 0; i < n; i++) {
        var f = lo * Math.pow(hi / lo, (i + r()) / n);
        list.push([f, (0.4 + 0.6 * r()) * Math.pow(f / lo, -(slope || 0)), t * Math.pow(lo / f, 0.42) * (0.6 + 0.8 * r()), r() * TAU]);
      }
      return ring(dst, sr, 1, list, k);
    }
    function vary(r, amount) { return 1 + (r() - 0.5) * 2 * amount; }

    shot('kick', 1, function (r, v, sr) {
      var x = blank(0.42, sr);
      skin(x, sr, 165, 54, 0.026, 0.34, 1); skin(x, sr, 330, 118, 0.02, 0.10, 0.32);
      puff(x, sr, r, { f: 3400, q: 0.7, t: 0.016, g: 0.42 }); puff(x, sr, r, { kind: 'lp', f: 420, t: 0.06, g: 0.25 });
      return drive(x, 1.5);
    });
    shot('kick_hard', 1, function (r, v, sr) {
      var x = blank(0.4, sr);
      skin(x, sr, 290, 56, 0.018, 0.32, 1); skin(x, sr, 900, 160, 0.006, 0.05, 0.5);
      puff(x, sr, r, { f: 4200, q: 0.6, t: 0.010, g: 0.6 });
      return drive(x, 2.4);
    });
    shot('kick_soft', 1, function (r, v, sr) {
      var x = blank(0.36, sr);
      skin(x, sr, 120, 52, 0.030, 0.30, 1); skin(x, sr, 210, 104, 0.02, 0.11, 0.30);
      puff(x, sr, r, { kind: 'lp', f: 1100, t: 0.022, g: 0.35 });
      return drive(x, 1.3);
    }, 32000);
    shot('kick_808', 1, function (r, v, sr) {
      var x = blank(1.0, sr);
      skin(x, sr, 150, 49, 0.024, 0.95, 1); puff(x, sr, r, { f: 1800, t: 0.008, g: 0.3 });
      return drive(x, 1.8);
    }, 32000);
    shot('kick_chip', 1, function (r, v, sr) {
      var x = blank(0.17, sr), p = 0;
      for (var i = 0; i < x.length; i++) {
        var t = i / sr; p += (42 + 300 * Math.exp(-t / 0.026)) / sr;
        var u = p % 1; x[i] = (Math.round((u < 0.5 ? u * 4 - 1 : 3 - u * 4) * 7.5) / 7.5) * Math.pow(1 - i / x.length, 0.7);
      }
      return x;
    });
    shot('stomp', 2, function (r, v, sr) {
      var x = blank(0.34, sr);
      skin(x, sr, 135, 68, 0.02, 0.2, 1); ring(x, sr, 178 * vary(r, 0.06), [[1, 1, 0.09], [1.52, 0.7, 0.07], [2.4, 0.5, 0.05]], 0.5);
      puff(x, sr, r, { kind: 'lp', f: 700, t: 0.07, g: 0.8 }); puff(x, sr, r, { f: 2400, t: 0.012, g: 0.2 });
      return drive(x, 1.4);
    });
    shot('snare', 3, function (r, v, sr) {
      var x = blank(0.30, sr), k = vary(r, 0.02);
      skin(x, sr, 250 * k, 188 * k, 0.018, 0.15, 0.62); skin(x, sr, 390 * k, 332 * k, 0.015, 0.09, 0.36);
      puff(x, sr, r, { hp: 1000, f: 4600, q: 0.45, t: 0.20, g: 0.80 }); puff(x, sr, r, { f: 2600, q: 0.8, t: 0.022, g: 0.75 });
      return drive(x, 1.4);
    });
    shot('snare_tight', 3, function (r, v, sr) {
      var x = blank(0.17, sr), k = vary(r, 0.02);
      skin(x, sr, 330 * k, 262 * k, 0.012, 0.08, 0.7); skin(x, sr, 560 * k, 446 * k, 0.01, 0.05, 0.4);
      puff(x, sr, r, { hp: 1600, f: 5200, q: 0.45, t: 0.115, g: 0.85 }); puff(x, sr, r, { f: 3100, t: 0.014, g: 0.8 });
      return drive(x, 1.5);
    });
    shot('snare_fat', 2, function (r, v, sr) {
      // the big room of the eighties, with a gate slammed on it
      var L = blank(0.36, sr);
      skin(L, sr, 230, 172, 0.02, 0.2, 0.8); skin(L, sr, 360, 296, 0.02, 0.12, 0.3);
      puff(L, sr, r, { f: 2600, t: 0.03, g: 0.7 });
      var R = new Float32Array(L);
      [L, R].forEach(function (x) { puff(x, sr, r, { kind: 'lp', hp: 260, f: 6200, t: 0.07, hold: 0.17, g: 0.52 }); drive(x, 1.4); });
      return [L, R];
    });
    shot('snare_march', 3, function (r, v, sr) {
      var x = blank(0.34, sr), k = vary(r, 0.02);
      skin(x, sr, 300 * k, 254 * k, 0.012, 0.12, 0.55); ring(x, sr, 410 * k, [[1, 0.5, 0.08], [1.62, 0.3, 0.05]], 0.7);
      puff(x, sr, r, { hp: 1500, f: 5600, q: 0.5, t: 0.24, g: 0.62 }); puff(x, sr, r, { f: 2900, t: 0.012, g: 0.9 });
      for (var i = 0; i < x.length; i++) x[i] *= 1 - 0.3 * (0.5 + 0.5 * Math.sin(i / sr * TAU * 74 + v)) * Math.min(1, i / (0.03 * sr));
      return x;
    });
    shot('snare_brush', 3, function (r, v, sr) {
      var x = blank(0.24, sr);
      puff(x, sr, r, { f: 3600, q: 0.5, a: 0.012, t: 0.16, g: 0.8 }); skin(x, sr, 260, 205, 0.015, 0.07, 0.35); puff(x, sr, r, { f: 1700, t: 0.02, g: 0.5 });
      return x;
    });
    shot('brush', 2, function (r, v, sr) {                        // stirring, not tapping
      var x = blank(0.36, sr);
      return puff(x, sr, r, { hp: 1200, f: v ? 3200 : 4600, q: 0.45, a: 0.11, t: 0.24, g: 1 });
    });
    shot('snare_chip', 2, function (r, v, sr) {
      var x = blank(0.15, sr), h = 0;
      for (var i = 0; i < x.length; i++) { if (i % (v ? 5 : 4) === 0) h = r() < 0.5 ? -1 : 1; x[i] = h * Math.pow(1 - i / x.length, 1.8) * 0.7; }
      skin(x, sr, 300, 170, 0.02, 0.07, 0.6);
      return x;
    });
    shot('clap', 3, function (r, v, sr) {
      var L = blank(0.24, sr), R = blank(0.24, sr);
      [0, 0.0095, 0.019, 0.029].forEach(function (t, i) {
        [L, R].forEach(function (x, c) {
          puff(x, sr, r, { f: 1250 * vary(r, 0.06), q: 1.3, t: i === 3 ? 0.15 : 0.012, at: t * vary(r, 0.12) + c * 0.0006, g: i === 3 ? 0.9 : 0.8 });
          puff(x, sr, r, { f: 2700, q: 0.9, t: i === 3 ? 0.06 : 0.008, at: t, g: 0.35 });
        });
      });
      return [L, R];
    });
    shot('snap', 2, function (r, v, sr) {                         // fingers
      var x = blank(0.12, sr);
      puff(x, sr, r, { f: 2500 * vary(r, 0.05), q: 2.2, t: 0.045, g: 1 }); puff(x, sr, r, { f: 1500, q: 3, t: 0.03, g: 0.5 });
      puff(x, sr, r, { f: 1100, q: 1, t: 0.008, at: 0, g: 0.3 });
      return x;
    });
    shot('rim', 2, function (r, v, sr) {
      var x = blank(0.09, sr);
      ring(x, sr, 810 * vary(r, 0.01), [[1, 1, 0.045], [2.13, 0.75, 0.03], [3.42, 0.4, 0.02]], 0.7); puff(x, sr, r, { f: 2600, t: 0.006, g: 0.5 });
      return x;
    });
    shot('stick', 2, function (r, v, sr) {
      var x = blank(0.07, sr);
      return ring(x, sr, 1720 * vary(r, 0.02), [[1, 1, 0.03], [1.48, 0.6, 0.026], [2.31, 0.4, 0.016]], 0.7);
    });
    function hat(t, a, hp) {
      return function (r, v, sr) {
        var n = Math.ceil((t + a) * 1.15 * sr), x = metal(n, sr, vary(r, 0.015) * 1.02);
        add(x, hiss(n, r), 0.32);
        sift(x, sr, 'hp', hp, 0.8); sift(x, sr, 'hp', hp * 0.8, 0.6); bump(x, sr, 9500, 1, 3);
        return shape(x, sr, a, t);
      };
    }
    shot('hat', 4, hat(0.055, 0.0006, 7000));
    shot('hat_open', 2, hat(0.40, 0.0008, 6600));
    shot('hat_foot', 2, hat(0.085, 0.004, 5600));
    shot('hat_chip', 2, function (r, v, sr) { var x = hiss(Math.ceil(0.04 * sr), r); sift(x, sr, 'hp', 6000, 0.7); return shape(x, sr, 0.0005, 0.03); });
    shot('open_chip', 1, function (r, v, sr) { var x = hiss(Math.ceil(0.16 * sr), r); sift(x, sr, 'hp', 5200, 0.7); return shape(x, sr, 0.0005, 0.14); });
    shot('ride', 3, function (r, v, sr) {
      var x = blank(1.2, sr), q = dice(77);
      plate(x, sr, q, 26, 1900, 9800, 1.5, 0.10); ring(x, sr, 3260 * vary(r, 0.004), [[1, 0.5, 0.5], [1.62, 0.55, 0.36], [2.31, 0.35, 0.24]], 0.8);
      puff(x, sr, r, { f: 5200, q: 0.8, t: 0.012, g: 0.55 }); puff(x, sr, r, { hp: 5200, f: 8000, q: 0.4, t: 0.5, g: 0.10 });
      return tail(x, sr, 0.3);
    });
    shot('crash', 2, function (r, v, sr) {
      var L = blank(2.0, sr), R = blank(2.0, sr), q = dice(31 + v * 7);
      [L, R].forEach(function (x) {
        plate(x, sr, q, 40, 820, 13500, 2.7, 0.075, -0.12);
        puff(x, sr, r, { hp: 2600, f: 6800, q: 0.35, a: 0.002, t: 1.8, g: 0.62 }); puff(x, sr, r, { f: 3000, q: 0.5, t: 0.09, g: 0.5 });
        tail(x, sr, 0.5);
      });
      return [L, R];
    });
    shot('swell', 1, function (r, v, sr) {                         // a cymbal rolled up from nothing: into a chorus
      var L = blank(1.7, sr), R = blank(1.7, sr), q = dice(12);
      [L, R].forEach(function (x) {
        plate(x, sr, q, 30, 900, 13000, 6, 0.08, -0.1); add(x, sift(hiss(x.length, r), sr, 'hp', 4200, 0.6), 0.22);
        for (var i = 0, n = x.length; i < n; i++) { var u = i / n; x[i] *= u < 0.92 ? Math.pow(u / 0.92, 2.6) : Math.pow((1 - u) / 0.08, 1.2); }
      });
      return [L, R];
    });
    shot('shaker', 4, function (r, v, sr) {
      var x = blank(0.12, sr);
      return puff(x, sr, r, { hp: 3600, f: v & 1 ? 7600 : 6500, q: 0.8, a: v & 1 ? 0.010 : 0.022, t: 0.055, g: 1 });
    });
    shot('tamb', 3, function (r, v, sr) {
      var x = blank(0.26, sr);
      for (var i = 0; i < 7; i++) ring(x, sr, 1, [[(5200 + 6200 * r()), 0.6 + 0.4 * r(), 0.10 + 0.12 * r()], [(8200 + 4800 * r()), 0.5, 0.08 + 0.08 * r()]], 0.24,
        r() * r() * 0.034);
      return puff(x, sr, r, { hp: 5200, f: 9000, q: 0.6, t: 0.06, g: 0.4 });
    });
    shot('sleigh', 3, function (r, v, sr) {
      var x = blank(0.30, sr);
      for (var i = 0; i < 13; i++) ring(x, sr, 3300 + 3900 * r(), [[1, 1, 0.09 + 0.09 * r()], [2.1, 0.4, 0.05]], 0.13, r() * 0.07);
      return x;
    });
    function skinned(f, t, slap, sf, list) {
      return function (r, v, sr) {
        var k = f * vary(r, 0.008), x = blank(t * 1.15, sr);
        skin(x, sr, k * 1.07, k, 0.012, t, 1); ring(x, sr, k, list || [[1.59, 0.34, t * 0.5], [2.14, 0.24, t * 0.35], [2.65, 0.12, t * 0.25]], 1);
        return puff(x, sr, r, { f: sf, q: 0.8, t: 0.012, g: slap });
      };
    }
    shot('conga_hi', 2, skinned(248, 0.30, 0.5, 1900)); shot('conga_lo', 2, skinned(172, 0.38, 0.4, 1500));
    shot('conga_mute', 3, skinned(226, 0.07, 0.5, 1100));
    shot('conga_slap', 2, function (r, v, sr) {
      var x = blank(0.12, sr), k = vary(r, 0.01);
      ring(x, sr, 330 * k, [[1, 0.6, 0.05], [2.3, 0.6, 0.045], [3.7, 0.5, 0.035]], 0.8);
      return puff(x, sr, r, { f: 2700, q: 0.8, t: 0.05, g: 1 });
    });
    shot('bongo_hi', 2, skinned(428, 0.14, 0.6, 2700)); shot('bongo_lo', 2, skinned(292, 0.18, 0.5, 2200));
    shot('tom_hi', 1, function (r, v, sr) { return tom(r, sr, 214, 0.36); }); shot('tom', 1, function (r, v, sr) { return tom(r, sr, 156, 0.44); });
    shot('tom_lo', 1, function (r, v, sr) { return tom(r, sr, 108, 0.55); });
    function tom(r, sr, f, t) {
      var x = blank(t * 1.15, sr);
      skin(x, sr, f * 1.45, f, 0.03, t, 1); skin(x, sr, f * 2.4, f * 1.6, 0.02, t * 0.4, 0.3); puff(x, sr, r, { f: 2200, t: 0.014, g: 0.45 });
      puff(x, sr, r, { kind: 'lp', f: 900, t: 0.07, g: 0.2 });
      return drive(x, 1.3);
    }
    shot('taiko', 2, function (r, v, sr) {
      var x = blank(1.1, sr), k = v ? 1.04 : 1;
      skin(x, sr, 118 * k, 66 * k, 0.035, 0.95, 1); skin(x, sr, 210 * k, 142 * k, 0.03, 0.34, 0.5); ring(x, sr, 66 * k, [[3.6, 0.18, 0.2], [4.8, 0.10, 0.14]], 1);
      puff(x, sr, r, { kind: 'lp', f: 1500, t: 0.05, g: 0.8 }); puff(x, sr, r, { kind: 'lp', f: 380, t: 0.5, g: 0.35 });
      return drive(x, 1.4);
    });
    shot('taiko_rim', 2, function (r, v, sr) {
      var x = blank(0.13, sr);
      ring(x, sr, 640 * vary(r, 0.02), [[1, 1, 0.07], [1.71, 0.8, 0.05], [2.9, 0.5, 0.03]], 0.8);
      return puff(x, sr, r, { f: 2300, t: 0.012, g: 0.6 });
    });
    shot('cowbell', 2, function (r, v, sr) {
      var x = blank(0.26, sr), a = 0, b = 0, k = vary(r, 0.004);
      for (var i = 0; i < x.length; i++) { a = (a + 562 * k / sr) % 1; b = (b + 845 * k / sr) % 1; x[i] = (a < 0.5 ? 0.5 : -0.5) + (b < 0.5 ? 0.5 : -0.5); }
      sift(x, sr, 'bp', 1500, 0.6); sift(x, sr, 'hp', 480, 0.7);
      for (i = 0; i < x.length; i++) { var t = i / sr; x[i] *= Math.exp(-t * 38) * 0.75 + Math.exp(-t * 15) * 0.4; }
      return tail(x, sr, 0.05);
    });
    shot('agogo_hi', 1, function (r, v, sr) { return ring(blank(0.34, sr), sr, 1244, [[1, 1, 0.3], [1.504, 0.4, 0.2], [2.62, 0.5, 0.12], [3.9, 0.2, 0.06]], 0.5); });
    shot('agogo_lo', 1, function (r, v, sr) { return ring(blank(0.38, sr), sr, 932, [[1, 1, 0.34], [1.504, 0.4, 0.22], [2.62, 0.5, 0.13], [3.9, 0.2, 0.06]], 0.5); });
    shot('triangle', 1, function (r, v, sr) {
      return tail(ring(blank(1.8, sr), sr, 1, [[1780, 0.18, 1.6], [2933, 0.22, 1.5], [4420, 0.55, 1.9], [5612, 0.35, 1.4], [6890, 0.5, 1.3], [8350, 0.3, 0.9],
        [10400, 0.2, 0.6]], 0.45), sr, 0.4);
    });
    shot('triangle_mute', 1, function (r, v, sr) {
      return ring(blank(0.14, sr), sr, 1, [[2933, 0.3, 0.08], [4420, 0.6, 0.10], [6890, 0.5, 0.08], [8350, 0.3, 0.06]], 0.5);
    });
    shot('block_hi', 2, function (r, v, sr) {
      return puff(ring(blank(0.10, sr), sr, 1190 * vary(r, 0.008), [[1, 1, 0.065], [2.42, 0.35, 0.03], [3.9, 0.12, 0.02]], 0.8), sr, r, { f: 3000, t: 0.004, g: 0.35 });
    });
    shot('block_lo', 2, function (r, v, sr) {
      return puff(ring(blank(0.12, sr), sr, 794 * vary(r, 0.008), [[1, 1, 0.08], [2.42, 0.35, 0.04], [3.9, 0.12, 0.02]], 0.8), sr, r, { f: 2200, t: 0.005, g: 0.35 });
    });
    shot('clave', 1, function (r, v, sr) { return ring(blank(0.10, sr), sr, 2480, [[1, 1, 0.075], [2.7, 0.08, 0.02]], 0.8); });
    shot('castanet', 3, function (r, v, sr) {
      var x = blank(0.09, sr); ring(x, sr, 1650 * vary(r, 0.05), [[1, 1, 0.022], [1.9, 0.7, 0.016], [3.1, 0.4, 0.01]], 0.7);
      return ring(x, sr, 1930 * vary(r, 0.05), [[1, 0.8, 0.02], [2.1, 0.5, 0.014]], 0.7, 0.014 + 0.008 * r());
    });
    shot('guiro', 2, function (r, v, sr) {
      var len = v ? 0.09 : 0.24, x = blank(len + 0.04, sr), n = v ? 7 : 19;
      for (var i = 0; i < n; i++) puff(x, sr, r, { f: 2500 + 900 * i / n, q: 2.4, t: 0.012, at: len * Math.pow(i / n, 0.85), g: 0.4 + 0.6 * i / n });
      return x;
    });
    shot('surdo', 1, function (r, v, sr) {
      var x = blank(0.8, sr); skin(x, sr, 112, 72, 0.03, 0.72, 1); skin(x, sr, 190, 132, 0.03, 0.2, 0.35);
      return drive(puff(x, sr, r, { kind: 'lp', f: 700, t: 0.04, g: 0.5 }), 1.4);
    });
    shot('surdo_mute', 1, function (r, v, sr) {
      var x = blank(0.2, sr); skin(x, sr, 130, 92, 0.02, 0.13, 1);
      return drive(puff(x, sr, r, { kind: 'lp', f: 900, t: 0.03, g: 0.6 }), 1.4);
    });
    shot('tamborim', 3, function (r, v, sr) {
      var x = blank(0.10, sr); ring(x, sr, 690 * vary(r, 0.01), [[1, 1, 0.07], [1.6, 0.6, 0.05], [2.3, 0.4, 0.035]], 0.6);
      return puff(x, sr, r, { f: 3300, t: 0.014, g: 0.7 });
    });
    shot('cuica', 3, function (r, v, sr) {
      var x = blank(v === 2 ? 0.11 : 0.20, sr), p = 0, a = [340, 610, 520][v], b = [560, 380, 560][v];
      for (var i = 0, n = x.length; i < n; i++) {
        var u = i / n; p += (a + (b - a) * u) / sr * TAU;
        x[i] = (Math.sin(p) + 0.45 * Math.sin(2 * p + 0.6) + 0.2 * Math.sin(3 * p)) * Math.sin(Math.PI * Math.pow(u, 0.6)) * (0.75 + 0.25 * Math.sin(p * 0.25));
      }
      return x;
    });
    shot('bodhran', 2, function (r, v, sr) {
      var x = blank(0.40, sr), f = v ? 1.32 : 1; skin(x, sr, 132 * f, 88 * f, 0.03, 0.32, 1); skin(x, sr, 230 * f, 176 * f, 0.03, 0.12, 0.45);
      puff(x, sr, r, { kind: 'lp', f: 1600, t: 0.022, g: 0.6 });
      return x;
    });
    shot('bodhran_tap', 3, function (r, v, sr) {
      var x = blank(0.12, sr); skin(x, sr, 230, 188, 0.02, 0.07, 0.8);
      return puff(x, sr, r, { f: 1500, q: 0.7, t: 0.02, g: 0.8 });
    });
    shot('dum', 2, function (r, v, sr) {
      var x = blank(0.45, sr); skin(x, sr, 150, 98, 0.025, 0.38, 1); skin(x, sr, 270, 205, 0.02, 0.12, 0.35);
      return puff(x, sr, r, { kind: 'lp', f: 1300, t: 0.02, g: 0.5 });
    });
    shot('tek', 3, function (r, v, sr) {
      var x = blank(0.14, sr); ring(x, sr, 760 * vary(r, 0.02), [[1, 0.8, 0.08], [1.63, 0.8, 0.07], [2.41, 0.6, 0.05], [3.4, 0.5, 0.04]], 0.6);
      return puff(x, sr, r, { f: 3800, q: 0.7, t: 0.02, g: 0.7 });
    });
    shot('ka', 3, function (r, v, sr) {
      var x = blank(0.09, sr); ring(x, sr, 620 * vary(r, 0.03), [[1, 0.7, 0.045], [1.63, 0.6, 0.04], [2.41, 0.4, 0.03]], 0.6);
      return puff(x, sr, r, { f: 2800, q: 0.7, t: 0.014, g: 0.55 });
    });
    shot('tabla_na', 2, function (r, v, sr) {
      var x = blank(0.34, sr); ring(x, sr, 294, [[1, 0.25, 0.14], [2, 1, 0.30], [3, 0.6, 0.20], [4, 0.35, 0.12], [5, 0.2, 0.08]], 0.6);
      return puff(x, sr, r, { f: 3200, t: 0.008, g: 0.5 });
    });
    shot('tabla_ge', 2, function (r, v, sr) {
      var x = blank(0.55, sr); skin(x, sr, v ? 74 : 84, v ? 118 : 96, 0.12, 0.45, 1); skin(x, sr, 170, 205, 0.1, 0.16, 0.3);
      return puff(x, sr, r, { kind: 'lp', f: 900, t: 0.02, g: 0.4 });
    });
    shot('zill', 1, function (r, v, sr) {
      return tail(ring(blank(1.1, sr), sr, 2790, [[1, 0.8, 1.0], [1.004, 0.6, 1.0], [2.08, 0.5, 0.7], [2.71, 0.3, 0.4], [3.6, 0.2, 0.25]], 0.4), sr, 0.2);
    });
    shot('gong', 1, function (r, v, sr) {
      var x = blank(3.2, sr), y = blank(3.2, sr);
      plate(x, sr, r, 16, 78, 620, 5, 0.2, 0.5); plate(y, sr, r, 26, 700, 4200, 3.4, 0.10, 0.5);
      for (var i = 0; i < y.length; i++) y[i] *= 1 - Math.exp(-i / (0.16 * sr));     // the shimmer blooms after the stroke
      add(x, y, 1); puff(x, sr, r, { kind: 'lp', f: 500, t: 0.09, g: 0.5 });
      return tail(x, sr, 1.1);
    }, 32000);
    shot('whip', 1, function (r, v, sr) {
      var x = blank(0.34, sr); puff(x, sr, r, { f: 700, f1: 4200, sec: 0.14, q: 1.2, a: 0.13, t: 0.02, g: 0.35 });
      puff(x, sr, r, { f: 2600, q: 0.6, t: 0.09, at: 0.145, g: 1 });
      return puff(x, sr, r, { hp: 3000, f: 6000, q: 0.6, t: 0.03, at: 0.145, g: 0.8 });
    });
    shot('hoof', 3, function (r, v, sr) {
      var x = blank(0.11, sr); ring(x, sr, [520, 610, 455][v] * vary(r, 0.02), [[1, 1, 0.06], [2.1, 0.4, 0.03]], 0.8);
      return puff(x, sr, r, { f: 1300, q: 0.9, t: 0.02, g: 0.6 });
    });
    shot('roll', 1, function (r, v, sr) {                          // a drum roll that grows, two beats at 120
      var x = blank(1.0, sr);
      for (var i = 0; i < 26; i++) {
        var t = i / 26 * 0.96, k = 0.25 + 0.75 * i / 26; puff(x, sr, r, { hp: 1300, f: 4800, q: 0.5, t: 0.09, at: t, g: k * 0.6 });
        skin(x, sr, 290, 240, 0.012, 0.06, k * 0.4, t);
      }
      return x;
    });

    // ------------------------------------------ things that hit and break
    shot('glass', 3, function (r, v, sr) {                        // one clear clink
      var x = blank(0.7, sr), f = 2350 * vary(r, 0.08);
      ring(x, sr, f, [[1, 0.8, 0.55], [1.003, 0.4, 0.5], [2.32, 0.6, 0.34], [3.1, 0.18, 0.2], [4.25, 0.3, 0.14]], 0.6);
      return tail(puff(x, sr, r, { hp: 5000, f: 8000, q: 0.6, t: 0.006, g: 0.4 }), sr, 0.15);
    });
    shot('shards', 3, function (r, v, sr) {                       // ...and a pane of it coming down
      var L = blank(1.05, sr), R = blank(1.05, sr);
      for (var i = 0; i < 46; i++) {
        var at = i < 14 ? r() * 0.03 : 0.03 + Math.pow(r(), 1.6) * 0.62, f = 2100 * Math.pow(4.6, r()), k = (i < 14 ? 0.26 : 0.20) * (1 - at * 0.8) * (0.4 + 0.6 * r()),
          p = r();
        [L, R].forEach(function (x, c) { ring(x, sr, f, [[1, 1, 0.10 + 0.22 * r()], [1.71, 0.5, 0.08], [2.6, 0.25, 0.05]], k * (c ? p : 1 - p), at); });
      }
      [L, R].forEach(function (x) { puff(x, sr, r, { hp: 2800, f: 6000, q: 0.4, t: 0.10, g: 0.7 }); puff(x, sr, r, { f: 1500, t: 0.03, g: 0.4 }); tail(x, sr, 0.2); });
      return [L, R];
    });
    shot('plank', 3, function (r, v, sr) {
      var x = blank(0.20, sr);
      ring(x, sr, 236 * vary(r, 0.08), [[1, 1, 0.13], [1.72, 0.7, 0.10], [2.9, 0.55, 0.065], [4.6, 0.3, 0.04], [6.7, 0.18, 0.025]], 0.6);
      return puff(x, sr, r, { f: 1900, q: 0.7, t: 0.014, g: 0.5 });
    });
    shot('anvil', 2, function (r, v, sr) {
      var x = blank(0.95, sr), f = 640 * vary(r, 0.03);
      ring(x, sr, f, [[1, 0.5, 0.35], [2.09, 0.8, 0.8], [2.83, 0.6, 0.62], [4.21, 0.6, 0.5], [5.87, 0.35, 0.34], [8.3, 0.2, 0.2], [2.1, 0.4, 0.8]], 0.36);
      puff(x, sr, r, { f: 4200, q: 0.6, t: 0.012, g: 0.6 });
      return tail(x, sr, 0.2);
    });
    shot('tin', 3, function (r, v, sr) {                          // a dented can, a pan lid
      var x = blank(0.5, sr);
      plate(x, sr, r, 14, 420, 5200, 0.55, 0.22, 0.1);
      return tail(puff(x, sr, r, { f: 2600, q: 0.6, t: 0.018, g: 0.5 }), sr, 0.12);
    });
    shot('china', 3, function (r, v, sr) {                        // a plate set down
      var x = blank(0.42, sr);
      ring(x, sr, 1160 * vary(r, 0.07), [[1, 0.6, 0.16], [2.31, 0.8, 0.26], [3.72, 0.4, 0.16], [5.4, 0.25, 0.1]], 0.55);
      return tail(puff(x, sr, r, { f: 3000, t: 0.006, g: 0.4 }), sr, 0.1);
    });
    shot('rubble', 3, function (r, v, sr) {                       // bricks landing on bricks
      var L = blank(0.62, sr), R = blank(0.62, sr);
      for (var i = 0; i < 24; i++) {
        var at = i < 4 ? r() * 0.012 : Math.pow(r(), 1.5) * 0.42, k = (1 - at * 1.5) * (0.3 + 0.7 * r()), p = r(), f = 380 + 1500 * r();
        [L, R].forEach(function (x, c) { puff(x, sr, r, { f: f, q: 1.4, t: 0.014 + 0.03 * r(), at: at, g: k * (c ? p : 1 - p) }); });
      }
      [L, R].forEach(function (x) { skin(x, sr, 210, 92, 0.02, 0.13, 0.5); puff(x, sr, r, { kind: 'lp', f: 1600, t: 0.08, g: 0.5 }); tail(x, sr, 0.1); });
      return [L, R];
    });
    shot('crunch', 4, function (r, v, sr) {
      var x = blank(0.19, sr);
      for (var i = 0; i < 13; i++) puff(x, sr, r, { f: 900 + 3600 * r(), q: 1.5, t: 0.006 + 0.012 * r(), at: Math.pow(r(), 1.2) * 0.12, g: 0.4 + 0.6 * r() });
      puff(x, sr, r, { f: 1500, q: 0.6, t: 0.05, g: 0.35 });
      return drive(unit(x), 3);                                   // squashed, so that no two are louder than each other
    });
    shot('wet', 3, function (r, v, sr) {                          // squelch
      var x = blank(0.34, sr);
      puff(x, sr, r, { f: 420 * vary(r, 0.15), f1: 1500, sec: 0.08, q: 3.2, a: 0.004, t: 0.10, g: 1 });
      puff(x, sr, r, { f: 1700, f1: 480, sec: 0.12, q: 2.6, t: 0.14, at: 0.045, g: 0.8 });
      for (var i = 0; i < 6; i++) { var f = 500 + 900 * r(); skin(x, sr, f, f * 1.7, 0.01, 0.03, 0.22, 0.04 + 0.16 * r()); }
      return puff(x, sr, r, { kind: 'lp', f: 380, t: 0.10, g: 0.9 });
    });
    shot('paper', 3, function (r, v, sr) {
      var x = hiss(Math.round(0.26 * sr), r), e = 0;
      sift(x, sr, 'hp', 1500, 0.7); bump(x, sr, 3400, 0.9, 6);
      for (var i = 0; i < x.length; i++) {
        if (i % 90 === 0) e = 0.25 + 0.75 * r() * r();
        var u = i / x.length; x[i] *= e * Math.pow(Math.sin(Math.PI * Math.pow(u, 0.7)), 1.3);
      }
      return x;
    });
    shot('gravel', 4, function (r, v, sr) {
      var x = blank(0.20, sr);
      for (var i = 0; i < 16; i++) puff(x, sr, r, { f: 1100 + 3400 * r(), q: 2, t: 0.004 + 0.008 * r(), at: 0.012 + Math.pow(r(), 0.9) * 0.13, g: 0.25 + 0.6 * r() });
      return puff(x, sr, r, { f: 700, q: 0.6, a: 0.008, t: 0.06, g: 0.5 });
    });
    shot('grass', 4, function (r, v, sr) {
      var x = blank(0.18, sr); puff(x, sr, r, { f: 2600 * vary(r, 0.15), q: 0.6, a: 0.018, t: 0.09, g: 0.6 });
      puff(x, sr, r, { hp: 3000, f: 5600, q: 0.6, a: 0.03, t: 0.07, at: 0.02, g: 0.35 });
      return puff(x, sr, r, { kind: 'lp', f: 420, t: 0.05, g: 0.8 });
    });
    shot('click', 3, function (r, v, sr) {
      var x = blank(0.03, sr); puff(x, sr, r, { f: 3000 * vary(r, 0.1), q: 1.2, t: 0.007, g: 1 });
      return ring(x, sr, 1900 * vary(r, 0.1), [[1, 1, 0.012]], 0.5);
    });
    shot('latch', 2, function (r, v, sr) {
      var x = blank(0.16, sr);
      [0, 0.055].forEach(function (t, i) {
        ring(x, sr, 1500 * vary(r, 0.1) * (i ? 0.7 : 1), [[1, 1, 0.03], [1.83, 0.6, 0.02], [3.2, 0.4, 0.014]], 0.5, t);
        puff(x, sr, r, { f: 2600, t: 0.01, at: t, g: 0.6 });
      });
      return x;
    });
    shot('creak', 2, function (r, v, sr) {
      // stick and slip: little jerks, quicker and quicker, in a wooden box
      var x = blank(0.72, sr), t = 0.01, u;
      while (t < 0.66) {
        u = t / 0.66;
        ring(x, sr, 520 + 360 * Math.sin(u * 2.6 + v), [[1, 1, 0.022], [1.9, 0.7, 0.016], [3.1, 0.5, 0.01]], 0.45 * Math.sin(Math.PI * Math.min(1, u * 1.1)) + 0.05, t);
        t += (0.0125 - 0.0062 * Math.sin(Math.PI * u)) * vary(r, 0.10);
      }
      return x;
    });
    shot('blast', 2, function (r, v, sr) {
      var L = blank(1.7, sr), R = blank(1.7, sr), k = vary(r, 0.04);
      [L, R].forEach(function (x) {
        puff(x, sr, r, { kind: 'lp', f: 5200, f1: 140, sec: 0.55, q: 0.8, t: 0.95, hold: 0.03, g: 1.1 }); puff(x, sr, r, { f: 2200, t: 0.03, g: 0.8 });
        puff(x, sr, r, { kind: 'lp', f: 220, a: 0.03, t: 1.4, g: 0.9 });
        for (var i = 0; i < 26; i++) puff(x, sr, r, { f: 500 + 2600 * r(), q: 1.6, t: 0.012 + 0.03 * r(), at: 0.12 + Math.pow(r(), 1.4) * 1.1, g: 0.28 * r() });
      });
      [L, R].forEach(function (x) {
        skin(x, sr, 170 * k, 40 * k, 0.08, 0.7, 0.85); puff(x, sr, r, { f: 700, q: 0.5, t: 0.4, g: 0.55 }); drive(x, 2.2); tail(x, sr, 0.4);
      });
      return [L, R];
    });
    shot('thunder', 2, function (r, v, sr) {
      var L = blank(3.4, sr), R = blank(3.4, sr), n = L.length, a = [], i;
      for (i = 0; i < 9; i++) a.push([i ? 0.15 + 1.9 * r() : 0.02, 0.1 + 0.35 * r(), 0.35 + 0.65 * r()]);
      [L, R].forEach(function (x) {
        var y = hiss(n, r); sift(y, sr, 'lp', 900, 0.7, 90, 2.4); sift(y, sr, 'lp', 1500, 0.7);
        for (var j = 0; j < n; j++) {
          var t = j / sr, e = 0;
          for (i = 0; i < 9; i++) { var d = t - a[i][0]; if (d > 0) e += a[i][2] * Math.exp(-d / a[i][1]) * Math.min(1, d * 40); }
          y[j] *= e * Math.exp(-t * 0.75);
        }
        add(x, unit(y), 1); puff(x, sr, r, { hp: 500, f: 2600, q: 0.4, t: 0.16, g: 0.6 }); puff(x, sr, r, { hp: 900, f: 3400, q: 0.5, t: 0.08, at: 0.07, g: 0.45 });
        tail(drive(x, 1.6), sr, 0.8);
      });
      return [L, R];
    }, 32000);
    V.thunder.slow = true;
    shot('tyres', 2, function (r, v, sr) {
      var n = Math.round(0.62 * sr), x = new Float32Array(n), p = [0, 0, 0], f = [860, 1130, 1420], w = [0, 0, 0];
      for (var i = 0; i < n; i++) {
        var u = i / n, y = 0;
        for (var j = 0; j < 3; j++) {
          if (i % 40 === 0) w[j] += (r() - 0.5) * 0.05 - w[j] * 0.12;
          p[j] += f[j] * (1 + w[j] + 0.05 * Math.sin(u * 9 + j) - 0.12 * u) / sr; y += Math.sin(TAU * p[j] + 1.6 * Math.sin(TAU * p[j] * 2)) * (1 - j * 0.25);
        }
        x[i] = y * (0.7 + 0.3 * (r() * 2 - 1)) * Math.min(1, u * 14) * Math.pow(1 - u, 0.8);
      }
      return sift(x, sr, 'bp', 1500, 0.5);
    });
    shot('steam', 1, function (r, v, sr) {
      var x = blank(0.9, sr);
      return tail(puff(x, sr, r, { hp: 2200, f: 5200, f1: 3400, q: 0.5, a: 0.03, t: 0.7, hold: 0.08, g: 1 }), sr, 0.2);
    });
    shot('zip', 1, function (r, v, sr) {                          // a tape spooling backwards
      var n = Math.round(0.8 * sr), x = new Float32Array(n), p = 0, q = 0;
      for (var i = 0; i < n; i++) {
        var u = i / n, f = 700 + 2100 * u * u + 260 * Math.sin(u * 70); p += f / sr; q += (15 + 26 * u) / sr;
        x[i] = (Math.sin(TAU * p) + 0.5 * Math.sin(TAU * p * 1.51) + 0.35 * (r() * 2 - 1)) * (0.45 + 0.55 * Math.pow(0.5 + 0.5 * Math.sin(TAU * q), 2)) * Math.min(1,
          u * 20, (1 - u) * 14);
      }
      return sift(x, sr, 'bp', 2100, 0.5);
    });
    shot('sprang', 2, function (r, v, sr) {                       // a long spring let go
      var n = Math.round(0.85 * sr), x = new Float32Array(n), p = 0, q = 0;
      for (var i = 0; i < n; i++) {
        var t = i / sr, w = 11 + 9 * t; q += w / sr; p += (v ? 235 : 190) * Math.pow(2, 0.75 * Math.exp(-t * 3) * Math.sin(TAU * q)) / sr;
        x[i] = (Math.sin(TAU * p + 2.4 * Math.exp(-t * 5) * Math.sin(TAU * p * 3.01)) +
          0.3 * Math.sin(TAU * p * 4.2) * Math.exp(-t * 9)) * Math.exp(-t * 5.2) * Math.min(1, t * 300);
      }
      return tail(x, sr, 0.15);
    });

    // -------------------------------------------- creatures and audiences
    function voiced(name, n, make, sr) { shot(name, n, make, sr || 22050); V[name].slow = true; }       // slow: not to be made in the middle of a frame
    voiced('meow', 3, function (r, v, sr) {
      return throat({ dur: 0.60 + 0.08 * v, k: vary(r, 0.07), f0: [[0, 430], [0.24, 760], [0.6, 700], [1, 440]],
        F: [[0, 340, 2000, 2900], [0.25, 860, 1650, 2900], [0.65, 820, 1200, 2700], [1, 430, 850, 2500]], env: [[0, 0], [0.10, 0.6], [0.3, 1], [0.78, 0.7], [1, 0]],
        breath: 0.05, tilt: 3000, vib: [7, 22] }, r, sr);
    });
    voiced('quack', 3, function (r, v, sr) {
      return drive(unit(throat({ dur: 0.15 + 0.03 * v, k: vary(r, 0.08), f0: [[0, 250], [0.25, 275], [1, 165]],
        F: [[0, 820, 1350, 2700], [0.4, 1080, 1600, 2900], [1, 700, 1250, 2500]], g: [0.6, 1, 0.7], bw: [120, 130, 220], env: [[0, 0], [0.08, 1], [0.6, 0.8], [1, 0]],
        rough: [62, 0.55], breath: 0.10, tilt: 5000 }, r, sr)), 2);
    });
    voiced('moo', 2, function (r, v, sr) {
      return throat({ dur: 1.15 + 0.15 * v, k: vary(r, 0.05), f0: [[0, 112], [0.22, 158], [0.7, 146], [1, 104]],
        F: [[0, 260, 900, 2200], [0.2, 480, 1000, 2300], [0.75, 430, 860, 2200], [1, 270, 700, 2000]], env: [[0, 0], [0.12, 0.7], [0.4, 1], [0.8, 0.7], [1, 0]],
        breath: 0.08, tilt: 1800, vib: [5, 16] }, r, sr);
    });
    voiced('woof', 3, function (r, v, sr) {
      return drive(unit(throat({ dur: 0.17, k: vary(r, 0.10), f0: [[0, 210], [0.18, 345], [1, 140]],
        F: [[0, 420, 1000, 2400], [0.25, 820, 1300, 2600], [1, 420, 900, 2300]], env: [[0, 0], [0.06, 1], [0.35, 0.8], [1, 0]], breath: 0.30, rough: [48, 0.35],
        tilt: 3500 }, r, sr)), 1.8);
    });
    voiced('ghost', 2, function (r, v, sr) {
      return throat({ dur: 1.5, k: v ? 1.12 : 1, f0: [[0, 250], [0.35, 440], [0.7, 390], [1, 230]],
        F: [[0, 330, 700, 2300], [0.4, 480, 900, 2500], [1, 320, 680, 2300]], env: [[0, 0], [0.25, 0.8], [0.5, 1], [1, 0]], breath: 0.30, tilt: 1200, vib: [5.6, 55] },
        r, sr);
    });
    voiced('dragon', 2, function (r, v, sr) {
      var x = throat({ dur: 1.45, k: vary(r, 0.06), f0: [[0, 66], [0.2, 98], [0.7, 82], [1, 52]],
        F: [[0, 380, 900, 2100, 3300], [0.25, 760, 1240, 2500, 3600], [1, 300, 760, 1900, 3000]], env: [[0, 0], [0.12, 0.9], [0.3, 1], [0.7, 0.7], [1, 0]],
        rough: [29, 0.7], breath: 0.55, jitter: 3, tilt: 4000, g: [1, 0.9, 0.6, 0.4] }, r, sr);
      puff(x, sr, r, { kind: 'lp', f: 1100, f1: 260, a: 0.15, t: 1.1, g: 0.5 });
      return tail(drive(unit(x), 2.6), sr, 0.2);
    });
    voiced('squeak', 3, function (r, v, sr) {
      var n = Math.round(0.13 * sr), x = new Float32Array(n), p = 0;
      for (var i = 0; i < n; i++) {
        var u = i / n; p += (1500 + 1500 * Math.sin(u * (2.4 + v * 0.5))) * 1.05 / sr;
        x[i] = (Math.sin(TAU * p) + 0.3 * Math.sin(2 * TAU * p)) * Math.sin(Math.PI * Math.pow(u, 0.55));
      }
      return x;
    }, 32000);

    function yell(r, i) {
      var oo = i % 3 === 2, k = 0.7 + 0.8 * r();
      return { dur: 0.75 + 0.6 * r(), f0: [[0, 230 * k], [0.18, 360 * k], [0.6, 340 * k], [1, 220 * k]],
        F: oo ? [[0, 360, 800, 2400], [1, 420, 900, 2400]] : [[0, 480, 1700, 2600], [0.25, 800, 1350, 2700], [1, 700, 1150, 2600]],
               env: [[0, 0], [0.08, 0.9], [0.55, 1], [1, 0]], breath: 0.12, tilt: 2600, vib: [5.5, 24] };
    }
    function talk(r) {
      var k = 0.62 + 0.8 * r(), F = [], E = [[0, 0]], P = [], n = 7, vow = [[500, 1500, 2500], [730, 1150, 2500], [390, 1900, 2600], [430, 900, 2300],
        [600, 1700, 2500]];
      for (var i = 0; i <= n; i++) {
        F.push([i / n].concat(vow[Math.floor(r() * 5)])); P.push([i / n, 165 * k * (1 + 0.3 * (r() - 0.5)) * (1.1 - 0.2 * i / n)]);
        if (i < n) E.push([(i + 0.35 + 0.2 * r()) / n, 0.5 + 0.5 * r()], [(i + 0.95) / n, 0.08]);
      }
      E.push([1, 0]);
      return { dur: 1.1 + 0.5 * r(), f0: P, F: F, env: E, breath: 0.10, tilt: 1800 };
    }
    function hush(ch, sr, hp, lp) { ch.forEach(function (x) { sift(x, sr, 'hp', hp, 0.6); sift(x, sr, 'lp', lp, 0.6); }); return ch; }
    voiced('cheer', 2, function (r, v, sr) {
      var ch = many({ dur: 1.9, kinds: 6, n: 26, spread: 0.7, voice: yell, when: function (q) { return Math.pow(q(), 1.8) * 0.9; } }, r, sr);
      hands(ch, sr, r, 70, function (q) { return 0.15 + q() * 1.55; }, 0.9);
      ch.forEach(function (x) { puff(x, sr, r, { f: 1500, q: 0.4, a: 0.10, t: 1.5, g: 0.9 }); tail(x, sr, 0.8); });
      return ch;
    });
    voiced('boo', 1, function (r, v, sr) {
      return many({ dur: 1.7, kinds: 5, n: 15, spread: 0.5, when: function (q) { return q() * 0.3; }, voice: function (q) {
        var k = 0.8 + 0.5 * q();
        return { dur: 1.2 + 0.2 * q(), f0: [[0, 150 * k], [0.2, 172 * k], [1, 118 * k]], F: [[0, 300, 760, 2300], [0.15, 390, 780, 2300], [1, 340, 700, 2200]],
          env: [[0, 0], [0.12, 1], [0.7, 0.8], [1, 0]], breath: 0.06, tilt: 1500 };
      } }, r, sr);
    });
    voiced('gasp', 2, function (r, v, sr) {
      return many({ dur: 0.55, kinds: 4, n: 11, spread: 0.4, when: function (q) { return q() * 0.07; }, voice: function () {
        return { dur: 0.36, f0: [[0, 240], [1, 420]], F: [[0, 520, 1450, 2600], [1, 950, 1850, 3200]], bw: [220, 260, 320],
          env: [[0, 0], [0.25, 0.5], [0.72, 1], [1, 0]], breath: 0.97, tilt: 6000 };
      } }, r, sr);
    });
    voiced('laugh', 2, function (r, v, sr) {
      return many({ dur: 1.35, kinds: 5, n: v ? 8 : 5, spread: 0.6, when: function (q) { return q() * q() * 0.10; }, voice: function (q) {
        var k = 0.75 + 0.8 * q(), E = [], n = 5, P = [];
        for (var i = 0; i < n; i++) {
          E.push([i / n, 0], [(i + 0.16) / n, 1 - i * 0.12], [(i + 0.45) / n, 0.35], [(i + 0.72) / n, 0]);
          P.push([i / n, (300 - i * 16) * k], [(i + 0.5) / n, (262 - i * 16) * k]);
        }
        E.push([1, 0]); P.push([1, 190 * k]);
        return { dur: 0.98 + 0.06 * q(), f0: P, F: [[0, 760, 1350, 2600], [1, 640, 1200, 2500]], env: E, breath: 0.24, tilt: 2600 };
      } }, r, sr);
    });
    voiced('applause', 2, function (r, v, sr) {
      var ch = hands([blank(2.3, sr), blank(2.3, sr)], sr, r, 430, function (q) { return Math.pow(q(), 1.25) * 2.0; }, 1);
      ch.forEach(function (x) { shape(x, sr, 0.10, 2.4, 1.0); tail(x, sr, 0.7); });
      return ch;
    }, 32000);
    voiced('applause_small', 2, function (r, v, sr) {
      var ch = hands([blank(1.3, sr), blank(1.3, sr)], sr, r, 62, function (q, i) {
        return i % 6 * 0.028 + Math.floor(i / 6) * 0.115 * (1 + 0.05 * q()) + 0.02 * q();
      }, 1);
      ch.forEach(function (x) { tail(x, sr, 0.5); });
      return ch;
    }, 32000);

    // --------------------------------------------- things that go on and on
    /* noise that comes round again: the filter takes a run-up through the end
       of the loop, so that the end flows into the beginning.  cut(u) moves the
       filter, u from 0 to 1 round the loop (whole turns of a sine, please) */
    function lap(N, r, sr, kind, cut, q) {
      var x = hiss(N, r), out = new Float32Array(N), c1 = 0, c2 = 0, k = 1 / (q || 0.7), a1 = 0, a2 = 0, a3 = 0;
      for (var i = N - Math.min(N, Math.round(0.4 * sr)), first = i; i < 2 * N; i++) {
        if (!(i & 31) || i === first) {
          var g = Math.tan(Math.PI * Math.min(0.45, (typeof cut === 'number' ? cut : cut((i % N) / N)) / sr)); a1 = 1 / (1 + g * (g + k)); a2 = g * a1; a3 = g * a2;
        }
        var v = x[i % N], v3 = v - c2, v1 = a1 * c1 + a2 * v3, v2 = c2 + a2 * c1 + a3 * v3;
        c1 = 2 * v1 - c1; c2 = 2 * v2 - c2;
        if (i >= N) out[i - N] = kind === 'lp' ? v2 : (kind === 'bp' ? v1 * k : v - k * v1 - v2);
      }
      return out;
    }
    function turn(u, n, ph) { return Math.sin(TAU * (n * u + (ph || 0))); }
    /* a small sound dropped into a loop, going round the end if it has to */
    function wrap(ch, src, at, k, pan) {
      var N = ch[0].length, gl = k * Math.cos(pan * 1.57), gr = k * Math.sin(pan * 1.57);
      at = Math.floor(at);
      for (var i = 0; i < src.length; i++) { var d = (at + i) % N; ch[0][d] += src[i] * gl; if (ch[1]) ch[1][d] += src[i] * gr; }
    }
    function round(name, sec, make, sr) {
      V[name] = { shot: true, looped: true, n: 1, sec: sec, sr: sr || 22050, make: function (r, v, s) {
        var N = Math.round(sec * s), ch = [new Float32Array(N), new Float32Array(N)];
        return make(ch, r, s, N) || ch;
      }, lo: 0, hi: 0, z: 1, a: 0, rel: -1, ring: true, trim: 1 };
    }
    function each(ch, fn) { for (var c = 0; c < 2; c++) for (var x = ch[c], i = 0, n = x.length; i < n; i++) x[i] = fn(x[i], i / n, i, c); }

    round('l_wind', 6, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) {
        var a = lap(N, r, sr, 'bp', function (u) {
          return 420 * Math.pow(2, 0.7 * turn(u, 2, c * 0.1) + 0.35 * turn(u, 5, 0.3));
        }, 1.3), b = lap(N, r, sr, 'bp', function (u) { return 900 * Math.pow(2, 0.5 * turn(u, 3, 0.2 + c * 0.1)); }, 7);
        for (var i = 0; i < N; i++) {
          var u = i / N; ch[c][i] = a[i] * (0.65 + 0.35 * turn(u, 2, c * 0.1)) + b[i] * 0.8 * Math.max(0, 0.4 + 0.6 * turn(u, 3, 0.2 + c * 0.1));
        }
      }
    });
    round('l_rain', 4, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) add(ch[c], lap(N, r, sr, 'bp', 4200, 0.4), 0.45);
      for (var i = 0; i < 420; i++) {
        var d = blank(0.02, sr);
        if (i % 4) puff(d, sr, r, { f: 1800 + 5200 * r(), q: 2, t: 0.004 + 0.006 * r(), g: 1 }); else skin(d, sr, 500 + 700 * r(), 900 + 700 * r(), 0.004, 0.014, 0.8);
        wrap(ch, d, r() * N, 0.25 + 0.75 * r() * r(), r());
      }
    }, 32000);
    round('l_river', 5, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) {
        add(ch[c], lap(N, r, sr, 'bp', function (u) { return 620 * Math.pow(2, 0.4 * turn(u, 3, c * 0.2)); }, 0.7), 0.5);
        add(ch[c], lap(N, r, sr, 'bp', 2200, 0.6), 0.14);
      }
      for (var i = 0; i < 260; i++) {
        var d = blank(0.07, sr), f = 420 + 1100 * r() * r(); skin(d, sr, f, f * (1.25 + 0.6 * r()), 0.02, 0.03 + 0.03 * r(), 1);
        wrap(ch, d, r() * N, 0.10 + 0.22 * r(), r());
      }
    });
    round('l_waves', 8, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) {
        var a = lap(N, r, sr, 'lp', function (u) { return 500 + 2600 * Math.pow(0.5 + 0.5 * turn(u, 1, -0.25), 3); }, 0.6), b = lap(N, r, sr, 'bp', 3600, 0.5);
        for (var i = 0; i < N; i++) {
          var u = i / N, s = Math.pow(0.5 + 0.5 * turn(u, 1, -0.25), 2); ch[c][i] = a[i] * (0.22 + 0.78 * s) + b[i] * 0.5 * Math.pow(Math.max(0, turn(u, 1, -0.36)), 3);
        }
      }
    });
    round('l_fire', 4, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) {
        var a = lap(N, r, sr, 'lp', function (u) { return 300 + 120 * turn(u, 7, c * 0.3) + 80 * turn(u, 17); }, 0.8);
        for (var i = 0; i < N; i++) ch[c][i] = a[i] * (0.9 + 0.35 * turn(i / N, 13, c * 0.2));
        add(ch[c], lap(N, r, sr, 'bp', 1500, 0.5), 0.06);
      }
      for (i = 0; i < 90; i++) {
        var d = blank(0.03, sr), hot = r(); puff(d, sr, r, { f: 900 + 3600 * r(), q: 1.4, t: 0.004 + 0.012 * hot, g: 1 });
        wrap(ch, d, (Math.floor(r() * 9) / 9 + r() * r() * 0.12) * N, 0.25 + 0.9 * hot * hot, r());
      }
    }, 32000);
    round('l_rolling', 3, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) {
        var a = lap(N, r, sr, 'lp', 260, 1.2), b = lap(N, r, sr, 'bp', 620, 1.4), g = lap(N, r, sr, 'lp', 9, 0.7), gm = peakOf(g) || 1;
        for (var i = 0; i < N; i++) { var w = 0.55 + 0.45 * g[i] / gm + 0.18 * turn(i / N, 26); ch[c][i] = a[i] * 1.2 * w + b[i] * 0.55 * w * w; }
      }
      for (i = 0; i < 40; i++) { var d = blank(0.05, sr); skin(d, sr, 260, 150, 0.01, 0.035, 1); wrap(ch, d, r() * N, 0.10 + 0.18 * r(), 0.3 + 0.4 * r()); }
    });
    round('l_engine', 1.2, function (ch, r, sr, N) {
      // sixty small explosions, no two alike, through one exhaust pipe
      var n = 54, step = N / n;
      for (var i = 0; i < n; i++) {
        var d = blank(0.055, sr), k = 0.8 + 0.2 * r() + (i % 2 ? 0 : 0.12) + (i % 4 ? 0 : 0.1); skin(d, sr, 170, 92, 0.006, 0.045, 1);
        puff(d, sr, r, { f: 560, q: 0.7, t: 0.022, g: 1.2 }); puff(d, sr, r, { f: 1700, q: 0.8, t: 0.008, g: 0.5 }); wrap(ch, d, i * step, k, 0.5);
      }
      each(ch, function (x) { return Math.tanh(x * 0.9); });
    });
    round('l_hum', 2, function (ch, r, sr) {
      each(ch, function (x, u, i, c) {
        var t = i / sr;
        return Math.sin(TAU * 100 * t) * 0.5 + Math.sin(TAU * 200 * t + c) * 0.42 + Math.sin(TAU * 300 * t) * 0.24 + Math.sin(TAU * 400 * t + 2 * c) * 0.2 +
          Math.sin(TAU * 700.5 * t) * 0.06 * (1 + turn(u, 3)) + Math.sin(TAU * 201 * t) * 0.16;
      });
      void r;
    });
    round('l_machine', 2, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) add(ch[c], lap(N, r, sr, 'lp', 180, 1), 0.5);
      for (var i = 0; i < 16; i++) {
        var d = blank(0.13, sr), s = i % 4;
        if (s === 0) { skin(d, sr, 150, 70, 0.02, 0.10, 1); puff(d, sr, r, { f: 900, t: 0.02, g: 0.5 }); } else if (s === 2) {
          ring(d, sr, 420, [[1, 0.6, 0.06], [2.7, 0.5, 0.05], [4.4, 0.3, 0.03]], 0.7); puff(d, sr, r, { f: 2400, t: 0.012, g: 0.3 });
        } else puff(d, sr, r, { hp: 2000, f: 4200, q: 0.6, a: 0.01, t: 0.06, g: 0.5 });
        wrap(ch, d, i / 16 * N, s === 0 ? 0.9 : 0.55, [0.5, 0.35, 0.6, 0.65][s]);
      }
    });
    round('l_siren', 2.4, function (ch, r, sr, N) {
      var p = 0, tot = 0, i;
      for (i = 0; i < N; i++) tot += 760 * Math.pow(2, 0.42 * turn(i / N, 1, -0.25)) / sr;
      var fix = Math.round(tot) / tot;
      for (i = 0; i < N; i++) {
        p += 760 * Math.pow(2, 0.42 * turn(i / N, 1, -0.25)) / sr * fix;
        var y = Math.sin(TAU * p) + 0.4 * Math.sin(2 * TAU * p) + 0.28 * Math.sin(3 * TAU * p) + 0.1 * Math.sin(5 * TAU * p); ch[0][i] = y; ch[1][i] = y;
      }
      void r;
    });
    round('l_murmur', 6, function (ch, r, sr, N) {
      var a = many({ dur: 6, kinds: 7, n: 62, spread: 0.7, around: true, voice: talk, when: function (q) { return q() * 6; } }, r, sr);
      hush(a, sr, 180, 2300);
      for (var c = 0; c < 2; c++) { add(ch[c], a[c], 1); add(ch[c], lap(N, r, sr, 'bp', 520, 0.6), 0.55); }
    });
    round('l_excited', 6, function (ch, r, sr, N) {
      var a = many({ dur: 6, kinds: 7, n: 60, spread: 0.8, around: true, voice: function (q, i) { return i % 2 ? yell(q, i) : talk(q); },
        when: function (q) { return q() * 6; } }, r, sr);
      hands(a, sr, r, 330, function (q) { return q() * 6; }, 0.9, true);
      for (var c = 0; c < 2; c++) { add(ch[c], a[c], 1); add(ch[c], lap(N, r, sr, 'bp', function (u) { return 1100 + 260 * turn(u, 3, c * 0.2); }, 0.5), 1.0); }
      for (var i = 0; i < 3; i++) {
        var d = blank(0.42, sr); skin(d, sr, 1500, 2350, 0.10, 0.5, 0.8); wrap(ch, tail(d, sr, 0.1), (i + 0.3 + 0.4 * r()) / 3 * N, 0.35, r());
      }
    });
    round('l_party', 6, function (ch, r, sr, N) {
      var a = many({ dur: 6, kinds: 6, n: 34, spread: 0.7, around: true, voice: talk, when: function (q) { return q() * 6; } }, r, sr), i, d;
      hush(a, sr, 220, 3200);
      for (var c = 0; c < 2; c++) { add(ch[c], a[c], 1); add(ch[c], lap(N, r, sr, 'bp', 700, 0.6), 0.3); }
      for (i = 0; i < 7; i++) { d = blank(0.3, sr); ring(d, sr, 2600 * vary(r, 0.2), [[1, 1, 0.24], [2.3, 0.6, 0.14]], 0.7); wrap(ch, d, r() * N, 0.22, r()); }
      for (i = 0; i < 12; i++) { d = blank(0.2, sr); skin(d, sr, 110, 62, 0.02, 0.15, 1); wrap(ch, d, i / 12 * N, 0.5, 0.5); }      // a beat through the wall
    });
    round('l_birds', 7, function (ch, r, sr, N) {
      for (var i = 0; i < 17; i++) {
        var f = 2300 + 2300 * r(), n = 2 + Math.floor(r() * 5), at = r() * N, k = 0.25 + 0.6 * r(), pan = r(), up = r() < 0.5 ? 1.25 : 0.8;
        for (var j = 0; j < n; j++) {
          var d = blank(0.10, sr); skin(d, sr, f * up, f, 0.02, 0.075, 1); wrap(ch, d, at + j * (0.09 + 0.05 * (i % 3)) * sr, k * (1 - j * 0.1), pan);
        }
      }
      for (var c = 0; c < 2; c++) add(ch[c], lap(N, r, sr, 'bp', 1400, 0.4), 0.05);
    }, 32000);
    round('l_night', 6, function (ch, r, sr, N) {
      for (var i = 0; i < 12; i++) for (var j = 0; j < 5; j++) {
        var d = blank(0.03, sr); ring(d, sr, i % 2 ? 4200 : 3750, [[1, 1, 0.022], [2, 0.2, 0.012]], 1);
        wrap(ch, d, (i / 12 + j * 0.006) * N, i % 2 ? 0.34 : 0.5, i % 2 ? 0.8 : 0.25);
      }
      for (i = 0; i < 4; i++) { d = blank(0.24, sr); skin(d, sr, 420, 390, 0.05, 0.2, 1); wrap(ch, d, (i / 4 + 0.05 * r()) * N, 0.3, r()); }
      for (var c = 0; c < 2; c++) add(ch[c], lap(N, r, sr, 'lp', 500, 0.6), 0.10);
    }, 32000);
    round('l_bubbles', 4, function (ch, r, sr, N) {
      for (var i = 0; i < 90; i++) {
        var d = blank(0.10, sr), f = 260 + 900 * r() * r(); skin(d, sr, f, f * 2.1, 0.035, 0.05 + 0.04 * r(), 1); wrap(ch, d, r() * N, 0.25 + 0.6 * r(), r());
      }
      for (var c = 0; c < 2; c++) add(ch[c], lap(N, r, sr, 'lp', 340, 0.8), 0.35);
    });
    round('l_train', 2.4, function (ch, r, sr, N) {
      for (var i = 0; i < 4; i++) [0, 0.11].forEach(function (t, j) {
        var d = blank(0.16, sr); skin(d, sr, 190, 105, 0.01, 0.09, 1); ring(d, sr, 760, [[1, 0.3, 0.07], [2.6, 0.25, 0.05]], 0.7);
        puff(d, sr, r, { f: 1300, t: 0.03, g: 0.5 }); wrap(ch, d, (i / 4 + t / 2.4) * N, j ? 0.7 : 0.9, 0.35 + 0.3 * j);
      });
      for (var c = 0; c < 2; c++) add(ch[c], lap(N, r, sr, 'lp', 420, 0.8), 0.7);
    });
    round('l_vacuum', 2, function (ch, r, sr, N) {
      var a = lap(N, r, sr, 'bp', 1500, 0.6), b = lap(N, r, sr, 'bp', 3600, 1.2);
      each(ch, function (x, u, i, c) {
        var t = i / sr;
        return a[(i + c * 900) % N] * 0.8 + b[(i + c * 500) % N] * 0.5 + 0.22 * Math.sin(TAU * 228 * t) + 0.16 * Math.sin(TAU * 456 * t + 1) +
          0.08 * Math.sin(TAU * 912.5 * t);
      });
    });
    round('l_skate', 2, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) {
        var a = lap(N, r, sr, 'bp', 2600, 0.6), b = lap(N, r, sr, 'bp', 700, 0.9);
        for (var i = 0; i < N; i++) ch[c][i] = a[i] * 0.7 + b[i] * 0.7 * (0.8 + 0.2 * turn(i / N, 31));
      }
    });
    round('l_drill', 1, function (ch, r, sr, N) {
      var a = lap(N, r, sr, 'bp', 2400, 0.8);
      each(ch, function (x, u, i, c) {
        var t = i / sr, s = (t * 112) % 1;
        return ((s * 2 - 1) * 0.6 + Math.sin(TAU * 672 * t) * 0.3) * (0.7 + 0.3 * turn(u, 28)) + a[(i + c * 700) % N] * 0.6;
      });
    });
    round('l_boil', 3, function (ch, r, sr, N) {
      for (var i = 0; i < 150; i++) {
        var d = blank(0.05, sr), f = 180 + 520 * r(); skin(d, sr, f, f * 1.8, 0.015, 0.035, 1); wrap(ch, d, r() * N, 0.2 + 0.5 * r(), r());
      }
      for (var c = 0; c < 2; c++) add(ch[c], lap(N, r, sr, 'bp', 2800, 0.5), 0.10);
    });
    round('l_clock', 1, function (ch, r, sr, N) {
      [[0, 2100], [0.5, 1650]].forEach(function (p) {
        var d = blank(0.06, sr); ring(d, sr, p[1], [[1, 1, 0.03], [2.4, 0.5, 0.02]], 0.8); puff(d, sr, r, { f: 3200, t: 0.006, g: 0.5 }); wrap(ch, d, p[0] * N, 1, 0.5);
      });
    });
    round('l_heart', 0.9, function (ch, r, sr, N) {
      [[0, 1], [0.32, 0.7]].forEach(function (p) {
        var d = blank(0.24, sr); skin(d, sr, 128, 66, 0.02, 0.18, 1); skin(d, sr, 260, 170, 0.02, 0.10, 0.6); puff(d, sr, r, { kind: 'lp', f: 700, t: 0.05, g: 0.4 });
        drive(d, 2); wrap(ch, d, p[0] * N, p[1], 0.5);
      });
    });
    round('l_static', 2, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) add(ch[c], lap(N, r, sr, 'bp', 2600, 0.4), 0.8);
      each(ch, function (x, u) { return x * (0.8 + 0.2 * turn(u, 9)); });
    });
    round('l_copter', 1, function (ch, r, sr, N) {
      for (var i = 0; i < 11; i++) {
        var d = blank(0.10, sr); puff(d, sr, r, { kind: 'lp', f: 620, a: 0.006, t: 0.06, g: 1 }); skin(d, sr, 130, 78, 0.02, 0.06, 0.8);
        wrap(ch, d, i / 11 * N, 0.9, 0.5);
      }
      for (var c = 0; c < 2; c++) add(ch[c], lap(N, r, sr, 'bp', 1500, 0.6), 0.16);
    });
    round('l_jet', 3, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) { add(ch[c], lap(N, r, sr, 'lp', 620, 0.7), 1); add(ch[c], lap(N, r, sr, 'bp', 1900, 0.6), 0.45); }
      each(ch, function (x, u, i, c) { return x * (0.88 + 0.12 * turn(u, 23, c * 0.2)); });
    });
    round('l_vinyl', 5, function (ch, r, sr, N) {
      for (var c = 0; c < 2; c++) add(ch[c], lap(N, r, sr, 'bp', 1900, 0.35), 0.05);
      for (var i = 0; i < 46; i++) {
        var d = blank(0.012, sr); puff(d, sr, r, { f: 1300 + 3600 * r(), q: 1.2, t: 0.002 + 0.004 * r(), g: 1 });
        wrap(ch, d, r() * N, 0.12 + 0.88 * Math.pow(r(), 4), 0.3 + 0.4 * r());
      }
    }, 32000);
    round('l_shimmer', 6, function (ch, r, sr, N) {
      for (var i = 0; i < 46; i++) {
        var d = blank(0.7, sr); ring(d, sr, 1046.5 * [1, 1.125, 1.25, 1.5, 1.6875, 2, 2.25, 2.5][i % 8], [[1, 1, 0.55], [2.76, 0.12, 0.2]], 1);
        for (var j = 0; j < 200; j++) d[j] *= j / 200;
        wrap(ch, d, r() * N, 0.12 + 0.2 * r(), r());
      }
    });
    round('l_drone', 6, function (ch, r, sr) {
      each(ch, function (x, u, i, c) {
        var t = i / sr, y = 0;
        for (var k = 1; k < 13; k++) y += Math.sin(TAU * k * 65.5 * t + k * k) * Math.pow(k, -0.6) * (0.65 + 0.35 * turn(u, k + 1, c * 0.25));
        return y;
      });
      void r;
    }, 16000);

    // ------------------------------------------------------------- rooms
    /* What a clap in there sounds like, for the reverb: [seconds, darkness
       (0..1), first wall (sec), early taps, wideness].  Rendered at the
       context's own rate, which a convolver insists on. */
    var ROOMS = { room: [0.45, 0.45, 0.004, 9], hall: [1.35, 0.5, 0.018, 12], plate: [1.0, 0.18, 0.001, 0], church: [2.0, 0.58, 0.03, 10], cave: [1.7, 0.75, 0.045, 7],
      spring: [1.15, 0.35, 0.03, 0], club: [0.7, 0.5, 0.008, 12], open: [0.9, 0.6, 0.07, 5] };
    function reverb(name, sr) {
      var o = ROOMS[name] || ROOMS.hall, N = Math.ceil(o[0] * 1.05 * sr), pre = Math.round(o[2] * sr), ch = [], e = 0;
      for (var c = 0; c < 2; c++) {
        var x = new Float32Array(N), r = dice(name.length * 97 + c * 13 + 5), y = 0, y2 = 0, i;
        for (i = pre; i < N; i++) {
          var t = (i - pre) / sr, k = 1 - o[1] * (1 - 0.65 * Math.exp(-t * 5 / o[0])) * 0.96;
          y += (r() * 2 - 1 - y) * k; y2 += (y - y2) * Math.min(1, k * 1.5);
          x[i] = y2 * Math.pow(0.001, t / o[0]) / Math.sqrt(k) * Math.min(1, t * 90 + (o[3] ? 0 : 1));
        }
        for (i = 0; i < o[3]; i++) x[Math.min(N - 1, Math.round(pre + (0.004 + 0.075 * Math.pow(r(), 1.3)) * sr * (0.6 + o[0] * 0.3)))] += (r() < 0.5 ? -1 :
          1) * (2.2 - 1.6 * i / o[3]);
        if (name === 'spring') {
          // a coil passes low notes sooner than high ones: every echo is a little 'drip'
          var z = new Float32Array(N), s = new Float32Array(90), p, m;
          z[pre] = 9; z[pre + Math.round((0.041 + c * 0.004) * sr)] = -6.5; z[pre + Math.round((0.083 + c * 0.006) * sr)] = 4.6; z[pre + Math.round(0.127 * sr)] = -3.2;
          z[pre + Math.round(0.171 * sr)] = 2.2;
          for (i = pre; i < Math.min(N, pre + 0.6 * sr); i++) {
            p = z[i];
            for (m = 0; m < 90; m++) { var w = s[m] + 0.62 * p, q = p - 0.62 * w; s[m] = q; p = w; }
            z[i] = p;
          }
          for (i = 0; i < N; i++) x[i] = x[i] * 0.45 + z[i] * 0.55;
        }
        sift(x, sr, 'hp', 170, 0.6);
        tail(x, sr, 0.08);
        for (i = 0; i < N; i++) e += x[i] * x[i];
        ch.push(x);
      }
      e = 1 / Math.sqrt(e / 2);
      gain(ch[0], e); gain(ch[1], e);
      return { sr: sr, ch: ch, loop: null };
    }

    // -------------------------------------------------------------- orders
    function make(name, zone, rate) {
      if (name.charAt(0) === '~') return reverb(name.slice(1), rate);
      var v = V[name], out, i;
      if (!v) return null;
      var seed = 7; for (i = 0; i < name.length; i++) seed = (Math.imul(seed, 31) + name.charCodeAt(i)) | 0;
      if (v.shot) {
        var got = v.make(dice(seed + zone * 101), zone, v.sr), ch = got[0] && got[0].length ? got : [got], p = 0;
        ch.forEach(function (x) { p = Math.max(p, peakOf(x)); });
        ch.forEach(function (x) { gain(x, 0.95 / (p || 1)); });
        if (v.looped) level(ch, v.sr, 0.16);
        out = { sr: v.sr, ch: ch, loop: v.looped ? [0, ch[0].length] : null };
      } else {
        out = v.make(v.o, hz(zone), seed + zone * 101);
        level(out.ch, out.sr, 0.16 * v.trim);
      }
      return out;
    }
    return { V: V, make: make, rooms: ROOMS, twice: twice };
  }

  /* =================================================================== 2
     KEYS, SCALES AND CHORDS. */
  var SCALES = {
    major: [0, 2, 4, 5, 7, 9, 11], minor: [0, 2, 3, 5, 7, 8, 10], dorian: [0, 2, 3, 5, 7, 9, 10], phrygian: [0, 1, 3, 5, 7, 8, 10],
    lydian: [0, 2, 4, 6, 7, 9, 11], mixolydian: [0, 2, 4, 5, 7, 9, 10], locrian: [0, 1, 3, 5, 6, 8, 10],
    harmonic: [0, 2, 3, 5, 7, 8, 11], melodic: [0, 2, 3, 5, 7, 9, 11], hijaz: [0, 1, 4, 5, 7, 8, 10], byzantine: [0, 1, 4, 5, 7, 8, 11],
      hungarian: [0, 2, 3, 6, 7, 8, 11]
  };
  /* five-note scales keep seven-note numbering (so 5 is always the fifth):
     a parent scale, and the degrees a tune should use */
  var FIVES = {
    penta: ['major', [1, 2, 3, 5, 6]], pentaminor: ['minor', [1, 3, 4, 5, 7]], blues: ['dorian', [1, 3, 4, 5, 7]],
    yo: ['major', [1, 2, 4, 5, 6]], 'in': ['phrygian', [1, 2, 4, 5, 6]], hirajoshi: ['minor', [1, 2, 3, 5, 6]]
  };
  var NAMES = { ionian: 'major', aeolian: 'minor', natural: 'minor', harmonicminor: 'harmonic', melodicminor: 'melodic', pentatonic: 'penta',
    minorpentatonic: 'pentaminor' };
  var LETTERS = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11 };

  /* a table's own entry: 'constructor' is not the name of a band */
  function own(table, name) { return Object.prototype.hasOwnProperty.call(table, name) ? table[name] : null; }
  function num(v, d) { v = +v; return v === v && v !== Infinity && v !== -Infinity ? v : d; }
  function within(v, d, lo, hi) { v = num(v, d); return v < lo ? lo : (v > hi ? hi : v); }

  /* 'F#', 'Bb', 'Am' -> [pitch class, says it is minor] */
  function readKey(k) {
    if (typeof k === 'number' && k === k) return [PK.mod(Math.round(k), 12), false];
    var m = /^\s*([A-Ga-g])([#b\u266f\u266d]*)\s*(m(?!aj)|min)?/.exec(String(k === undefined || k === null ? 'C' : k));
    if (!m) return [0, false];
    var n = LETTERS[m[1].toLowerCase()];
    for (var i = 0; i < m[2].length; i++) n += /[#\u266f]/.test(m[2][i]) ? 1 : -1;
    return [PK.mod(n, 12), !!m[3]];
  }
  function readScale(name, minor) {
    name = String(name || (minor ? 'minor' : 'major')).toLowerCase().replace(/[^a-z]/g, '');
    name = own(NAMES, name) || name;
    var five = own(FIVES, name);
    if (!five && !own(SCALES, name)) name = minor ? 'minor' : 'major';
    return { name: name, notes: SCALES[five ? five[0] : name], use: five ? five[1] : [1, 2, 3, 4, 5, 6, 7] };
  }

  var ROMAN = { i: 1, ii: 2, iii: 3, iv: 4, v: 5, vi: 6, vii: 7 };
  /* 'ii7', 'bVII', 'V7/V', 'Isus4', 'viio7', 'IV/5' (its fifth in the bass)
     or plain names, 'F#m7'.  -> {r: root (0..11), iv: [0, 4, 7, ...], bass,
     deg: [semitones above the root of its 1st, 2nd ... 7th]} */
  function chord(sym, key, scale) {
    var text = String(sym === undefined || sym === null ? 'I' : sym).trim(), m, root, minor = false, rest = '', S = scale.notes, low = null;
    var slash = /^(.+)\/([^/]+)$/.exec(text);
    if (slash) {
      if (/^[b#]?[ivIV]+/.test(slash[2])) {                       // V7/V: the five of five
        var to = chord(slash[2], key, scale), as = readScale(to.iv[1] === 3 ? 'minor' : 'major');
        return chord(slash[1], to.r, as);
      }
      text = slash[1]; low = slash[2];
    }
    if ((m = /^([b#]?)(vii|vi|v|iv|iii|ii|i|VII|VI|V|IV|III|II|I)(.*)$/.exec(text))) {
      var d = ROMAN[m[2].toLowerCase()];
      minor = m[2] === m[2].toLowerCase(); rest = m[3];
      root = S[d - 1];
      if (m[1]) root = SCALES.major[d - 1] + (m[1] === 'b' ? -1 : 1);
      else if (!minor && S[2] === 3 && d === 6) root = 8;          // in anything minor, VI and VII are the big flat ones...
      else if (!minor && d === 7) root = 10;
      else if (minor && d === 7 && /^(o|\u00b0|dim|\u00f8)/.test(rest)) root = 11;     // ...and viio leans on the tonic
      root = PK.mod(root + key, 12);
    } else if ((m = /^([A-G])([#b]*)(.*)$/.exec(text))) {
      root = readKey(m[1] + m[2])[0]; rest = m[3];
      if (/^(m(?!aj)|min|-)/.test(rest)) { minor = true; rest = rest.replace(/^(min|m|-)/, ''); }
    } else { root = PK.mod(key, 12); }
    var third = minor ? 3 : 4, fifth = 7, seventh = null, more = [];
    if (/^(o|\u00b0|dim)/.test(rest)) { third = 3; fifth = 6; if (/7/.test(rest)) seventh = 9; }
    else if (/^(\u00f8|m7b5|7b5)/.test(rest) && (minor || rest[0] !== '7')) { third = 3; fifth = 6; seventh = 10; }
    else {
      if (/(\+|aug|#5)/.test(rest)) fifth = 8;
      if (/b5/.test(rest)) fifth = 6;
      if (/(maj|M)(7|9)/.test(rest)) seventh = 11;
      else if (/(^|sus\d?|m)(7|9|11|13)/.test(rest)) seventh = 10;
      if (/6/.test(rest)) more.push(9);
      if (/(^|[^b#])9/.test(rest)) more.push(14);
      if (/b9/.test(rest)) more.push(13);
      if (/#9/.test(rest)) more.push(15);
      if (/#11/.test(rest)) more.push(18); else if (/11/.test(rest)) more.push(17);
      if (/b13/.test(rest)) more.push(20); else if (/13/.test(rest)) more.push(21);
      if (/sus2/.test(rest)) third = 2; else if (/sus/.test(rest)) third = 5;
      if (/^5/.test(rest)) third = null;
    }
    var iv = [0];
    if (third !== null) iv.push(third);
    iv.push(fifth);
    if (seventh !== null) iv.push(seventh);
    iv = iv.concat(more);
    // the seven notes that go with it: the key's own, bent wherever the chord says otherwise
    var at = S.indexOf(PK.mod(root - key, 12)), deg = [];
    for (var j = 0; j < 7; j++) {
      deg.push(at >= 0 ? PK.mod(S[(at + j) % 7] - S[at], 12) : ((third === 3 ? SCALES.dorian : SCALES.mixolydian)[j]));
    }
    if (third !== null) { if (third === 3 || third === 4) deg[2] = third; else if (third === 5) { deg[2] = 5; deg[3] = 5; } else deg[2] = 2; }
    deg[4] = fifth;
    if (seventh !== null) deg[6] = seventh; else if (third === 4 && deg[6] === 10 && at === 0 && S[6] === 11) deg[6] = 11;
    if (third === 4 && deg[1] === 1 && scale.name !== 'hijaz' && scale.name !== 'byzantine' && scale.name !== 'phrygian' && scale.name !== 'in') deg[1] = 2;
    var bass = null;
    if (low !== null) bass = low === '1' ? key : (/^[2-7]$/.test(low) ? PK.mod(root + deg[+low - 1], 12) : readKey(low)[0]);
    return { s: String(sym), r: root, iv: iv, bass: bass, deg: deg, minor: third === 3, tense: seventh === 10 && third === 4 };
  }
  /* a degree counted from 1 (8 is the octave, 0 the seventh below), or as
     text: 'b3', "#4'", '5,' -> semitones above the tonic of ``notes`` */
  function degree(d, notes) {
    var up = 0, n = d;
    if (typeof d !== 'number') {
      var m = /^([b#]*)(-?\d+)([',]*)/.exec(String(d));
      if (!m) return null;
      for (var i = 0; i < m[1].length; i++) up += m[1][i] === '#' ? 1 : -1;
      for (i = 0; i < m[3].length; i++) up += m[3][i] === "'" ? 12 : -12;
      n = +m[2];
    }
    n = Math.round(n) - 1;
    return notes[PK.mod(n, 7)] + 12 * Math.floor(n / 7) + up;
  }

  /* =================================================================== 3
     READING A SONG.  Strings and lists in, one flat list of events out. */
  function trimBar(s) { return String(s).replace(/[|\s]/g, ''); }

  /* "1 - 3 5 | [1 2 3] . b7 -"  -> [[step, degree, steps long, level, slide]] */
  function readNotes(text, perBar, bars) {
    if (Array.isArray(text)) {
      return text.map(function (n) { return [num(n[0], 0), n[1], Math.max(0.1, num(n[2], 1)), within(n[3], 0.8, 0, 1), n[4]]; });
    }
    var rows = String(text || '').split('|').filter(function (b) { return b.trim(); }), out = [], last = null;
    if (!rows.length) return out;
    function cell(tok, at, len) {
      if (tok === '.' || tok === '') { last = null; return; }
      if (tok === '-' || tok === '_') { if (last) last.forEach(function (n) { n[2] += len; }); return; }
      if (tok[0] === '[') {
        var kids = split(tok.slice(1, -1));
        kids.forEach(function (k, i) { cell(k, at + len * i / kids.length, len / kids.length); });
        return;
      }
      var loud = /!/.test(tok) ? 1 : (/\?/.test(tok) ? 0.5 : 0.8), slide = /~/.test(tok) ? '~' : undefined;
      last = tok.replace(/[!?~]/g, '').split('+').filter(function (d) { return /[\d<>x]/.test(d); }).map(function (d) {
        var n = [at, /^-?\d+$/.test(d) ? +d : d, len, loud, slide];
        out.push(n);
        return n;
      });
    }
    function split(s) { return s.match(/\[[^\]]*\][!?~]*|\S+/g) || []; }
    for (var b = 0; b < bars; b++) {
      var cells = split(rows[b % rows.length]), w = perBar / Math.max(1, cells.length);
      cells.forEach(function (t, i) { cell(t, b * perBar + i * w, w); });
      if (b % rows.length === rows.length - 1 && b < bars - 1) last = null;
    }
    return out;
  }

  /* which chord holds when: 'ii7 V7' in one entry shares the bar */
  function readChords(list, perBar, bars, key, scale) {
    if (typeof list === 'string') list = list.indexOf('|') >= 0 ? list.split('|') : list.trim().split(/\s+/);
    list = (list || []).filter(function (c) { return String(c).trim(); });
    if (!list.length) list = ['I'];
    var out = [], known = {};
    for (var b = 0; b < bars; b++) {
      var two = String(list[b % list.length]).trim().split(/[\s_]+/), w = perBar / two.length;
      for (var i = 0; i < two.length; i++) {
        if (two[i] === '-' || two[i] === '%') { if (out.length) { out[out.length - 1].e += w; continue; } two[i] = 'I'; }
        out.push({ s: b * perBar + i * w, e: b * perBar + (i + 1) * w, c: known[two[i]] || (known[two[i]] = chord(two[i], key, scale)) });
      }
    }
    return out;
  }
  function chordAt(list, step) {
    for (var i = 0; i < list.length; i++) if (step < list[i].e - 0.001) return i;
    return list.length - 1;
  }

  /* The notes of a chord as a hand would find them: near the last ones, in
     lo..hi, n of them.  open spreads them wider.  An instrument that has the
     bass covered may leave the root out of a rich chord. */
  function voicing(c, lo, hi, n, was, open) {
    var pcs = [], iv = c.iv, i, k;
    for (i = 0; i < iv.length; i++) { k = PK.mod(iv[i], 12); if (pcs.indexOf(k) < 0) pcs.push(k); }
    if (pcs.length > n && pcs.length > 3) pcs = pcs.filter(function (p) { return p !== 7; });       // the fifth goes first,
    if (pcs.length > n && pcs.length > 3) pcs = pcs.filter(function (p) { return p !== 0; });       // then the root
    pcs.sort(function (a, b) { return a - b; });
    var best = null, cost = 1e9, mid = (lo + hi) / 2;
    for (var bottom = lo; bottom <= lo + 14; bottom++) {
      var j = pcs.indexOf(PK.mod(bottom - c.r, 12));
      if (j < 0) continue;
      var v = [bottom], at = bottom;
      for (i = 1; i < n; i++) {
        var step = PK.mod(pcs[(j + i) % pcs.length] - pcs[(j + i - 1) % pcs.length], 12) || 12;
        at += step;
        v.push(at);
      }
      if (open && n > 2) { v[1] += 12; v.sort(function (a, b) { return a - b; }); }
      if (v[n - 1] > hi + 5) continue;
      var e = Math.abs(v.reduce(function (a, b) { return a + b; }, 0) / n - mid) * 0.35;
      if (was) for (i = 0; i < n; i++) e += Math.abs(v[i] - was[Math.min(i, was.length - 1)]);
      for (i = 1; i < n; i++) if (v[i] - v[i - 1] < 2 || (v[i] < 52 && v[i] - v[i - 1] < 4)) e += 4;       // no mud down low, no rub
      if (e < cost) { cost = e; best = v; }
    }
    return best || [lo, lo + 4, lo + 7].slice(0, n);
  }

  /* what joins when: a part plays while lo <= intensity (< hi) */
  var JOIN = { pad: 0, arp: 0.2, bass: 0.35, comp: 0.45, perc: 0, lead: 0.68, counter: 0.84, timp: 0.6 };
  var SOFT = { hat: 1, shaker: 1, tamb: 1, sleigh: 1, triangle: 1, triangle_mute: 1, ride: 1, brush: 1, block_hi: 1, block_lo: 1, clave: 1, stick: 1, bongo_hi: 1,
    bongo_lo: 1, conga_mute: 1, hoof: 1, zill: 1, castanet: 1, snap: 1, swell: 1 };
  var ALIAS = { open: 'hat_open', hihat: 'hat', hats: 'hat', bd: 'kick', sd: 'snare', tambourine: 'tamb', woodblock: 'block_hi', wood: 'block_hi', conga: 'conga_hi',
    bongo: 'bongo_hi', timpani: 'timp', cymbal: 'crash' };
  var ROLES = {
    //         level   place  reverb echo  lowest highest notes
    lead:    { vol: 1.00, pan: 0.00, send: 0.20, echo: 0.16 },
    counter: { vol: 0.62, pan: -0.42, send: 0.24, echo: 0.10 },
    comp:    { vol: 0.50, pan: 0.38, send: 0.14, echo: 0.00, lo: 50, hi: 69, n: 4 },
    pad:     { vol: 0.42, pan: 0.00, send: 0.30, echo: 0.00, lo: 50, hi: 70, n: 4 },
    arp:     { vol: 0.46, pan: -0.5, send: 0.24, echo: 0.18, lo: 60, hi: 79, n: 4 },
    bass:    { vol: 0.86, pan: 0.00, send: 0.03, echo: 0.00 },
    timp:    { vol: 0.80, pan: 0.10, send: 0.30, echo: 0.00 },
    drums:   { vol: 0.92, pan: 0.00, send: 0.10, echo: 0.00 }
  };
  var BAND = { lead: 'flute', counter: 'clarinet', comp: 'epiano', pad: 'pad', arp: 'harp', bass: 'finger', timp: 'timp' };
  /* loudness of each drum beside the others */
  var DRUMS = {
    kick: 0.95, kick_hard: 0.92, kick_soft: 0.95, kick_808: 0.95, kick_chip: 0.72, stomp: 0.9, snare: 0.66, snare_tight: 0.60, snare_fat: 0.66, snare_march: 0.52,
      snare_brush: 0.42, brush: 0.22, snare_chip: 0.42,
    clap: 0.52, snap: 0.42, rim: 0.42, stick: 0.40, hat: 0.24, hat_open: 0.24, hat_foot: 0.24, hat_chip: 0.24, open_chip: 0.22, ride: 0.26, crash: 0.40, swell: 0.17,
      shaker: 0.22, tamb: 0.30, sleigh: 0.30,
    conga_hi: 0.55, conga_lo: 0.62, conga_mute: 0.34, conga_slap: 0.50, bongo_hi: 0.46, bongo_lo: 0.50, tom_hi: 0.66, tom: 0.70, tom_lo: 0.76, taiko: 0.95,
      taiko_rim: 0.42, cowbell: 0.30, agogo_hi: 0.30, agogo_lo: 0.32,
    triangle: 0.18, triangle_mute: 0.20, block_hi: 0.34, block_lo: 0.38, clave: 0.30, castanet: 0.34, guiro: 0.26, surdo: 0.95, surdo_mute: 0.70, tamborim: 0.32,
      cuica: 0.30, bodhran: 0.85, bodhran_tap: 0.40,
    dum: 0.85, tek: 0.46, ka: 0.34, tabla_na: 0.50, tabla_ge: 0.80, zill: 0.20, gong: 0.55, whip: 0.45, hoof: 0.42, roll: 0.50
  };
  /* where the small things of the kit stand: left (-1) or right (1) of the drummer */
  var SIDE = { hat: 1, hat_open: 1, hat_foot: 1, hat_chip: 1, open_chip: 1, ride: -1, shaker: -1, tamb: 1, sleigh: -1, conga_hi: 1, conga_mute: 1, conga_slap: 1,
    conga_lo: -1, bongo_hi: -1, bongo_lo: 1, tom_hi: 1, tom_lo: -1, cowbell: 1, agogo_hi: 1, agogo_lo: -1, triangle: 1, triangle_mute: 1, block_hi: 1, block_lo: -1,
    clave: -1, castanet: 1, guiro: -1, tamborim: -1, cuica: 1, taiko_rim: 1, tek: 1, ka: -1, zill: 1, hoof: -1, snap: -1, brush: -1, bodhran_tap: 1, stick: 1 };
  var CHOKE = { hat: 'hat_open', hat_foot: 'hat_open', hat_chip: 'open_chip', surdo_mute: 'surdo' };

  /* a hand crosses the strings in this long (sec from one to the next) */
  var STRUM = { steel: 0.013, nylon: 0.012, uke: 0.009, twang: 0.012, mute: 0.006, mandolin: 0.008, banjo: 0.010, lute: 0.018, oud: 0.016, harp: 0.030, koto: 0.028,
    sitar: 0.02, harpsichord: 0.007, piano: 0.003, clav: 0.003, pizz: 0.004 };

  /* 'x..X..o.' -> [[step, steps long, level, letter], ...]; '-' holds */
  function readHits(text, total) {
    text = trimBar(text);
    var out = [], n = text.length;
    if (!n) return out;
    for (var i = 0; i < total; i++) {
      var c = text[i % n], v = 0.8;
      if (c === '.' ) continue;
      if (c === '-' || c === '_') { var l = out[out.length - 1]; if (l && Math.abs(l[0] + l[1] - i) < 0.01) l[1]++; continue; }
      if (c >= '1' && c <= '9') v = c / 9; else if (c === 'o' || c === 'g') v = 0.36; else if (c !== c.toLowerCase()) v = 1;
      out.push([i, 1, v, c]);
    }
    return out;
  }

  /* '0.1.2.1.' -> [[step, steps long, which note of the chord], ...] */
  var ARPS = { up: '0123', down: '3210', updown: '012321', alberti: '0212', broken: '0.1.2.1.', octaves: '0.4.' };
  function readArp(text, total) {
    text = trimBar(own(ARPS, String(text)) || (text === 'hold' || text === true ? '0123' : text));
    var out = [], on = null;
    for (var i = 0; i < total && text; i++) {
      var c = text[i % text.length];
      if (c === '-' || c === '_') { if (on) on[1]++; } else if (c >= '0' && c <= '9') out.push(on = [i, 1, +c]); else on = null;
    }
    return out;
  }

  var OTHER = { bars: 1, chords: 1, shift: 1, use: 1, vol: 1, drums: 1, note: 1, name: 1 };
  var cooked = [];
  /* A song, worked out: every event with its time in seconds.  Kept, so
     asking twice costs nothing. */
  function compile(song) {
    for (var q = 0; q < cooked.length; q++) if (cooked[q][0] === song) return cooked[q][1];
    var src = song;
    song = song && typeof song === 'object' ? song : {};
    var beats = Math.round(within(song.beats, 4, 1, 16)), div = Math.round(within(song.div, 4, 1, 12)), perBar = beats * div;
    var bpm = within(song.bpm, 110, 20, 400), beat = 60 / bpm, stepLen = beat / div, k = readKey(song.key), key = k[0], scale = readScale(song.scale, k[1]);
    var swing = within(song.swing, 0, 0, 0.8), pair = div * (+song.swingOn === 8 ? 1 : 0.5), half = 0.5 * (1 + swing);
    var tonic = 60 + key - (key > 6 ? 12 : 0), kit = song.kit || {}, band = song.instruments || {}, sections = song.sections || {},
      loose = within(song.loose, 0, 0, 40) / 1000;
    var ev = [], bars = [], parts = {}, marks = [], step0 = 0, S = null;
    var order = (song.order || Object.keys(sections)).filter(function (n) { return sections[n]; });

    /* swing: the second half of every pair comes late, and whatever lies
       between bends with it */
    function secs(step) {
      if (!swing || pair < 1.5) return step * stepLen;
      var p = step / pair, i = Math.floor(p + 1e-9), f = p - i;
      return (i + (f < 0.5 ? f * 2 * half : half + (f - 0.5) * 2 * (1 - half))) * pair * stepLen;
    }
    function part(role, as) {
      if (parts[role]) return parts[role];
      var r = own(ROLES, as) || ROLES.counter, b = band[role], o = parts[role] = {}, x;
      for (x in r) o[x] = r[x];
      if (typeof b === 'string') o.i = b; else if (b) { for (x in b) o[x] = b[x]; if (b.vol !== undefined) o.vol = r.vol * num(b.vol, 1); }
      o.i = o.i || o.inst || own(BAND, role) || 'flute';
      return o;
    }
    /* one event; o says who plays it and from what intensity to what */
    function put(o, step, len, midi, v, late) {
      // nobody but a machine plays exactly on the grid (the tune and the drums do: they are what a game is timed by)
      if (loose && o.role !== 'lead' && o.role !== 'drums') late = (late || 0) + ((ev.length * 7919 % 101) / 101 - 0.4) * loose;
      var at = S.from + step, t = Math.max(0, secs(at) + (late || 0)) - (late || 0),
        e = { t: t + (late || 0), d: Math.max(0.03, secs(at + len) - t), p: o.role, i: o.inst, n: midi, v: v > 1 ? 1 : (v > 0.02 ? v : 0.02), lo: o.lo, hi: o.hi,
        beat: at / div, bar: S.bar + Math.floor(step / perBar + 1e-6), section: S.name };
      ev.push(e);
      return e;
    }
    /* pads, strums and stabs, and broken chords */
    function chordal(text, o, who, kind) {
      var was = null, oct = 12 * o.oct;
      var tones = S.chords.map(function (c) { return (was = voicing(c.c, num(who.low, who.lo), num(who.high, who.hi), num(who.n, 4), was, who.open)); });
      if (kind === 'arp') {
        readArp(text, S.total).forEach(function (a) {
          var v = tones[chordAt(S.chords, a[0])], i = a[2];
          put(o, a[0], a[1] * o.gate, v[i % v.length] + 12 * Math.floor(i / v.length) + oct, (a[0] % perBar === 0 ? 0.9 : (a[0] % div === 0 ? 0.8 : 0.66)) * o.vol);
        });
        return;
      }
      (text === 'hold' ? S.chords.map(function (c) { return [c.s, (c.e - c.s) * 1.02, 0.8, 'x']; }) : readHits(text, S.total)).forEach(function (h) {
        var ci = chordAt(S.chords, h[0]), v = tones[ci], c = h[3].toLowerCase(),
          len = text === 'hold' ? h[1] : (h[1] > 1 ? Math.min(h[1], S.chords[ci].e - h[0]) : o.gate);
        if (c === 'b') v = [v[0] - (v[0] > 55 ? 12 : 0)]; else if (c === 't') v = v.slice(1); else if (c === 'u') v = v.slice(-3).reverse();
        v.forEach(function (m, j) { put(o, h[0], len, m + oct, h[2] * o.vol * (c === 'u' ? 0.72 : 1) * (j ? 0.94 : 1), j * num(who.strum, STRUM[o.inst] || 0)); });
      });
    }
    /* one note at a time: tunes follow the key, basses follow the chord */
    function tuneful(text, o, who, kind) {
      var follow = o.follow || (kind === 'bass' || kind === 'timp' ? 'chord' : 'key'), last = null, floor = kind === 'bass' ? 31 : (kind === 'timp' ? 41 : tonic - 5),
        given = Array.isArray(text);
      readNotes(text, perBar, S.bars).forEach(function (n) {
        if (n[0] < 0 || n[0] >= S.total) return;
        var ci = chordAt(S.chords, n[0]), c = S.chords[ci].c, d = n[1], nx = ci + 1 < S.chords.length ? S.chords[ci + 1].c : S.after, up, m, dead = d === 'x';
        if (/^>\d/.test(d)) { c = nx; d = d.slice(1); }              // a note of the chord to come, before it does
        var root = floor + PK.mod(c.r - floor, 12);
        if (dead) m = last === null ? root : last - 12 * o.oct;
        else if (d === '>' || d === '<') {                          // a step below, or above, wherever the harmony goes next
          var to = floor + PK.mod((nx.bass === null ? nx.r : nx.bass) - floor, 12);
          m = d === '>' ? to - 1 : to + (scale.notes.indexOf(PK.mod(to + 1 - key, 12)) >= 0 ? 1 : 2);
        } else if (follow === 'chord') {
          up = degree(d, c.deg);
          if (up === null) return;
          m = root + up;
          if (c.bass !== null && +d === 1) { m = floor + PK.mod(c.bass - floor, 12); if (m - root > 7) m -= 12; else if (root - m > 7) m += 12; }
        } else {
          up = degree(d, scale.notes);
          if (up === null) return;
          m = tonic + S.shift + up;
        }
        m += 12 * o.oct;
        var e = put(o, n[0], given ? n[2] : n[2] * o.gate, m, n[3] * o.vol * (dead ? 0.6 : 1));
        e.deg = n[1];
        if (dead) e.d = 0.045;
        if (n[4] && last !== null && last !== m) { e.b = last - m; e.bt = Math.min(0.12, e.d * 0.45); } else if (typeof n[4] === 'number') {
          e.b = n[4]; e.bt = Math.min(0.12, e.d * 0.45); }
        last = m;
      });
    }
    function drummed(L) {
      if (!L || typeof L !== 'object') return;
      Object.keys(L).forEach(function (d) {
        if (typeof L[d] !== 'string') return;
        var g = own(ALIAS, d) || d, voice = kit[d] || kit[g] || g, o = { role: 'drums', inst: voice, lo: num(L.lo, SOFT[g] ? 0 : 0.42), hi: num(L.hi, 9) },
          off = num(L.late && L.late[d], 0) / 1000, vol = num(L.vol, 1) * S.vol;
        readHits(L[d], S.total).forEach(function (h) {
          var c = h[3], v = h[2] * vol, w = o;
          if (g === 'hat' && c === 'o') { w = { role: 'drums', inst: kit.open || 'hat_open', lo: o.lo, hi: o.hi }; v = 0.8 * vol; }
          (c === 'f' ? [[0, 0.4, -0.026], [0, 1.1, 0]] : c === 'r' ? [[0, 0.75, 0], [0.5, 0.9, 0]] : c === 'R' ?
            [[0, 0.6, 0], [0.25, 0.66, 0], [0.5, 0.76, 0], [0.75, 0.9, 0]] : [[0, 1, 0]]).forEach(function (x) {
            var e = put(w, h[0] + x[0], 1, null, Math.min(1, v * x[1]), Math.max(-secs(S.from + h[0]), off + x[2]));
            e.drum = g;
          });
        });
      });
    }

    var again = song.loop === undefined ? (order.length > 1 && /^intro/i.test(order[0]) ? 1 : 0) :
      Math.round(within(song.loop, 0, 0, Math.max(0, order.length - 1)));
    /* the first chord of a section: what the end of the one before leads to */
    function opening(name) {
      var x = sections[name];
      return readChords(x.chords || song.chords || ['I'], perBar, 1, PK.mod(key + Math.round(num(x.shift, 0)), 12), scale)[0].c;
    }

    order.forEach(function (name, nth) {
      var sec = sections[name], list = sec.chords || song.chords || ['I'], n = Math.round(within(sec.bars, Array.isArray(list) ? list.length : 4, 1, 256)),
        shift = Math.round(num(sec.shift, 0));
      S = { name: name, from: step0, bar: bars.length, bars: n, total: n * perBar, shift: shift, vol: num(sec.vol, 1),
        chords: readChords(list, perBar, n, PK.mod(key + shift, 12), scale),
        after: opening(order[nth + 1] || order[again]) };
      marks.push({ name: name, step: step0, bar: S.bar, bars: n, chords: S.chords });
      for (var b = 0; b < n; b++) bars.push({ t: secs(step0 + b * perBar), section: name, nth: nth, chord: S.chords[chordAt(S.chords, b * perBar)].c });
      Object.keys(sec).forEach(function (role) {
        if (OTHER[role] || !sec[role]) return;
        var own = typeof sec[role] === 'object' && !Array.isArray(sec[role]) ? sec[role] : { notes: sec[role] }, kind = own.as || role, who = part(role, kind);
        var o = { role: role, inst: (sec.use || {})[role] || own.inst || who.i, lo: num(own.lo, num(who.join, JOIN[kind] === undefined ? 0.7 : JOIN[kind])),
          hi: num(own.hi, 9), vol: num(own.vol, 1) * S.vol, oct: Math.round(num(own.oct, num(who.oct, 0))), gate: num(own.gate, num(who.gate, 0.92)),
          follow: own.follow || who.follow };
        (kind === 'pad' || kind === 'comp' || kind === 'arp' ? chordal : tuneful)(own.notes === undefined ? 'hold' : own.notes, o, who, kind);
      });
      var layers = typeof sec.drums === 'string' ? grooveOf(sec.drums, perBar) : sec.drums;
      if (layers) (Array.isArray(layers) ? layers : [layers]).forEach(drummed);
      step0 += S.total;
    });
    ev.sort(function (a, b) { return a.t - b.t || (a.p < b.p ? -1 : 1); });
    /* the chord under a beat of the song */
    function under(at) {
      for (var i = marks.length - 1; i >= 0; i--) if (at * div >= marks[i].step - 0.001) return marks[i].chords[chordAt(marks[i].chords, at * div - marks[i].step)].c;
      return null;
    }
    // a slip of the pen should not just be silence
    var odd = Object.create(null);
    ev.forEach(function (e) { if (!foundry().V[e.i] && !odd[e.i]) { odd[e.i] = 1; grumble('no such instrument or drum: ' + e.i); } });
    // what greets the band when it suddenly grows (Deck.latch): whatever cymbal it owns
    var lift = kit.open === 'open_chip' ? 'open_chip' : (ev.some(function (e) { return e.i === 'crash'; }) ? 'crash' : 'triangle');
    var out = { song: src, lift: lift, ev: ev, bars: bars, parts: parts, marks: marks, bpm: bpm, beat: beat, beats: beats, perBar: perBar, stepLen: stepLen,
      chordAt: under, key: key, tonic: tonic, scale: scale, len: secs(step0), loopAt: marks[again] ? secs(marks[again].step) : 0, once: !!song.once,
      room: song.room || 'hall', echo: song.echo, gain: num(song.gain, 1) * 1.1 };
    cooked.push([src, out]);
    if (cooked.length > 10) cooked.shift();
    return out;
  }

  /* The public list: every note of one pass through the song, in order.
       {t, dur (sec), beat, bar, section, part, inst, midi, degree, vel, drum} */
  PK.songEvents = function (song, part) {
    var c = compile(song), out = [];
    c.ev.forEach(function (e) {
      if (part && e.p !== part) return;
      out.push({ t: e.t, dur: e.d, beat: e.beat, bar: e.bar, section: e.section, part: e.p, inst: e.i, midi: e.n, degree: e.deg, vel: e.v, drum: e.drum });
    });
    out.seconds = c.len;
    return out;
  };

  /* =================================================================== 4
     THE BANDS.  Thirty of them, each written down the way a bandleader would
     hand it out: what they play on, the chords they like, what the drummer,
     the bass and the strummer do, and a handful of tunes to grow from.

       gain    evens the bands out (measured: soundcheck.js --trims)
       bpm     [slowest, fastest]      swing, on (8 or 16)   beats, div
       scale   from gloomy to sunny    room, echo [beats, how much]
       band    who may play what (one is picked)     kit     which drums
       maj/min a and b: eight bars of chords, a space apart; _ halves a bar
       drums   lo (quiet times), on [verse, chorus], up (on top, when it is
               busy), fill (the last bar of eight)
       bass, comp, arp   [verse, chorus], a bar or two each
       hook, reply, high   two-bar tunes, a letter a step: 0-9 are steps of
               the scale above wherever the tune starts, a-g below it, - holds,
               . rests.  They are bent to fit the chords, turned over, mixed.
     All of it is written for this game; nothing here is anybody's song. */
  var STYLES = {
    chip: {
      gain: 0.79, bpm: [134, 158], scale: ['minor', 'mixolydian', 'major'], room: 'room', echo: [0.75, 0.24],
      band: { lead: ['pulse', 'chipsq'], counter: ['chipsq'], arp: ['chip'], bass: ['chiptri'], pad: ['square'] }, join: { arp: 0, pad: 0, bass: 0.3 },
      kit: { kick: 'kick_chip', snare: 'snare_chip', hat: 'hat_chip', open: 'open_chip' }, vol: { pad: 0.55, arp: 0.8, bass: 1.05 },
      maj: { a: ['I I vi vi IV IV V V', 'I V vi IV I V IV V', 'I bVII IV I I bVII IV V'],
        b: ['IV V iii vi ii V I I', 'vi IV I V vi IV V V', 'bVI bVII I I bVI bVII V V'] },
      min: { a: ['i i VI VII i i VI VII', 'i VII VI V i VII VI V', 'i iv VII III i iv V i'],
        b: ['VI VII i i VI VII V V', 'iv VII III VI iv V i i', 'III VII i VI III VII V V'] },
      drums: { lo: { hat: 'x...x...x...x.x.' }, on: [{ kick: 'x.....x.x.....x.', snare: '....x.......x...', hat: 'x.x.x.x.x.x.x.x.' },
        { kick: 'x..x..x.x..x..x.', snare: '....x.......x..x', hat: 'x.x.x.xox.x.x.xo' }], up: { hat: '.4.4.4.4.4.4.4.4', snare: '......o..o....o.' },
        fill: [{ kick: 'x.......x.......', snare: '....x...x.x.xxxx' }, { kick: 'x..x..x.........', snare: '....x..x..x.xxxx' }] },
      bass: ['1 1 8 1 1 8 1 8', '1 . 1 1 8 . 8 5'], comp: null, arp: ['0123012301230123', '0210321032104321'], pad: 'hold', gate: { bass: 0.8 },
      hook: ['0-2-4-2-7--4--2-|4--2--0-1---2---', '4.4.4-5-7--5--4-|2.2.2-4-5--4--2-', '0--0--2-4--4--5-|7---5-4-2-------', '7-4-2-4-7-4-2-4-|8--7--5-4-------'],
      reply: ['4-4-5-4-2--0--2-|1---2-1-a-------', '0-1-2-4-2--1--0-|1--a--1-2-------', '5--4--2-4--2--1-|2---4---2-------'],
      high: ['4-------5---7---|8-----7-5-------', '7---5---4---2---|4-----2-1---2---', '2--4--7-5--4--2-|4--5--7-8-------'], tune: { harmony: 'thirds', color: 1.2 }
    },
    lofi: {
      gain: 1.29, bpm: [70, 84], swing: 0.36, scale: ['dorian', 'minor', 'major'], room: 'room', echo: [0.75, 0.22], bed: 'vinyl',
      band: { lead: ['vibes', 'epiano', 'kalimba', 'flute'], counter: ['nylon', 'vibes'], comp: ['epiano', 'nylon'], pad: ['warm'], arp: ['kalimba', 'harp'],
        bass: ['finger', 'upright'] },
      kit: { kick: 'kick_soft', snare: 'snare_brush', hat: 'hat', open: 'hat_foot' }, vol: { lead: 0.9, comp: 1.15, bass: 1.05 }, n: { comp: 4 },
      maj: { a: ['Imaj9 vi9 ii9 V13 Imaj9 vi9 ii9 V13', 'IVmaj7 iii7 vi9 vi9 IVmaj7 iii7 ii9 V13', 'IVmaj7 III7 vi7 Imaj7 IVmaj7 III7 vi7 V13'],
        b: ['iii7 VI7 ii9 V13 iii7 VI7 ii9 V13', 'IVmaj7 iv6 iii7 VI7 ii9 V13 Imaj9 Imaj9'] },
      min: { a: ['i9 iv9 VII9 IIImaj7 i9 iv9 VII9 IIImaj7', 'i9 VImaj7 ii7b5 V7 i9 VImaj7 ii7b5 V7', 'i9 v7 iv9 v7 i9 v7 iv9 V7'],
        b: ['VImaj7 v7 i9 i9 VImaj7 v7 iv9 V7', 'iv9 VII9 IIImaj7 VImaj7 ii7b5 V7 i9 i9'] },
      drums: { lo: { hat: '4.3.4.3.4.3.4.3.', rim: '............o...' },
        on: [{ kick: 'x.....x..x......', snare: '....x.......x...', hat: 'x.4.x.4.x.4.x.4.', late: { snare: 14 } },
        { kick: 'x..x....x.x.....', snare: '....x..o....x...', hat: 'x.4.x.44x.4.x.4o', late: { snare: 14 } }],
        up: { hat: '...3...3.3.3...3', shaker: '..x...x...x...x.', rim: '.......o..o.....' },
        fill: [{ kick: 'x.....x..x......', snare: '....x.......x.oo', hat: 'x.4.x.4.x.......' }] },
      bass: ['1 - - - . . 1 . . 5 - - . . 3 >', '1 - - - - . 5 . 8 - 7 - 5 - > .'], comp: ['x-----..x--.....', 'x---..x-....x-..'],
        arp: ['..2...1...3.....', '....2..1....3..2'], pad: 'hold',
      hook: ['..4-2-1-2-------|....0-1-2---1-..', '4---5-4-2---....|..1-2---1-a-....', '..0-2-4---5-4---|2-----........1-'],
        reply: ['..2-1-0-1-----..|........0-1-....', '..5-4-2-4-------|....2-1-2-......'],
        high: ['7-----5-4-------|..4-5---4-2-....', '4---7---5-4-2---|4-----2-1---....'], tune: { color: 0.4, harmony: 'none', grace: 0.12 }
    },
    orchestral: {
      gain: 0.78, bpm: [104, 128], scale: ['minor', 'mixolydian', 'major', 'lydian'], room: 'hall',
      band: { lead: ['horn', 'trumpet', 'violin'], counter: ['flute', 'violin', 'clarinet'], comp: ['brass'], pad: ['strings', 'choir'], arp: ['spic'], bass: ['cello'],
        timp: ['timp'] }, join: { arp: 0.1, comp: 0.7, bass: 0.3 }, vol: { arp: 0.9, comp: 0.95, bass: 0.95, pad: 1.15, lead: 1.05 }, n: { arp: 3, comp: 3 },
      maj: { a: ['I V/7 vi IV I V/7 IV V', 'I bVII IV I I bVII bVI V', 'I II IV I I II IV V'],
        b: ['vi IV I V vi IV V V', 'bVI bVII I I bVI bVII I V', 'IV V iii vi ii IV V V'] },
      min: { a: ['i VI III VII i VI iv V', 'i i VII VII VI VI V V', 'i iv VI V i iv V i'], b: ['VI VII i III VI VII V V', 'iv VII III VI ii7b5 V i V'] },
      drums: { lo: { triangle: 'x...............|................' }, on: [{ taiko: 'x.....x.x.......', snare_march: '..o.o.oox.o.o.oo' },
        { taiko: 'x..x..x.x.x.x...', snare_march: 'x.oox.oox.oox.oo', crash: 'x...............|................' }],
        up: { taiko_rim: '..x...x...x...x.', tamb: '....x.......x...' },
        fill: [{ taiko: 'x...x...x.x.x.x.', snare_march: 'x.x.x.x.xxxxxxxx' },
        { taiko: 'x..x..x...x.xx..', roll: '........x.......', snare_march: 'x..x..x.........' }] },
      bass: ['1 - - - 1 - 5 -', '1 - 1 1 5 - 1 -'], comp: ['x---....x-x-....', 'x-..x-x---......'], arp: ['0.2.1.2.0.2.1.2.', '0012012001201212'], pad: 'hold',
        timp: ['1 . . . . . . . 5, . . . . . 5, .', '1 . . 1 . . 5, . 1 . . . 5, . 5, 5,'],
      hook: ['0-----0-4-----2-|5---4-2-4-------', '0---4-----5-4-2-|1---2---0-------', 'c---0-----1-2---|4-----2-1-------', '4---7-----5-4---|2-4-5---4-------'],
        reply: ['2-----1-0---a---|1-----2-1-------', '5---4---2---1---|2-------a-------'],
        high: ['7-------5-------|4---5---2-------', '4-----5-7---8---|7-------5-------', '7-----8-9---7---|8---7-5-4-------'], tune: { harmony: 'thirds', color: 1.2 }
    },
    march: {
      gain: 1.21, bpm: [108, 120], scale: ['harmonic', 'major', 'major'], room: 'open', trio: 5,
      band: { lead: ['trumpet', 'flute', 'recorder'], counter: ['bone', 'horn', 'clarinet'], comp: ['horn', 'brass'], bass: ['tuba'], pad: ['horn'] },
        join: { comp: 0.12, pad: 0, bass: 0.3 }, vol: { bass: 0.95, comp: 0.9, pad: 0.7 }, n: { comp: 3, pad: 3 },
      maj: { a: ['I I V7 V7 V7 V7 I I', 'I IV I V7 I IV V7 I', 'I VI7 ii V7 I VI7 II7 V7'],
        b: ['I I I I V7 V7 V7 I', 'I IV V7 I vi II7 V7 V7', 'I V7 I IV I II7 V7 I'] },
      min: { a: ['i i V7 V7 V7 V7 i i', 'i iv V7 i VI III ii7b5 V7'], b: ['i i iv iv V7 V7 i i', 'VI III V7 i iv i V7 V7'] },
      drums: { lo: { snare_march: 'o..oo.oo' }, on: [{ kick: 'x...x...x...x...', crash: '3...3...3...3...', snare_march: 'X..ox.ooX.oox.oo' },
        { kick: 'x...x...x...x...', crash: '4.......4.......', snare_march: 'x.oox..ox.oox.oo' }],
        up: { triangle: '..x...x...x...x.', snare_march: '.o...o...o...o..' },
        fill: [{ kick: 'x...x...x.......', crash: 'x...x...x.......', snare_march: 'X..oX..oXxxxxxxx' }] },
      bass: ['1 . 5, . 1 . 5, .', '1 . 5, . 1 . > .'], comp: ['..x...x...x...x.', '..x...x...x.x.x.'], pad: 'hold', gate: { bass: 0.7, comp: 0.55 },
      hook: ['4--54-2-0---2---|4--54-2-1-------', '0-2-4---2-4-7---|5-4-2-4-1-------', '7--75---4--42---|1-2-4-5-4-------', '0--01-2-4---4---|5--54-2-4-------'],
        reply: ['2--42-1-0---a---|1-2-1-a-1-------', '5-4-5-7-4---2---|2-1-2-4-2-------'],
        high: ['4-------5---4---|2-----1-0-------', '2---4---7-------|5-----4-2-------', '4---5-4-2---4---|1---2-1-0-------'],
        tune: { harmony: 'thirds', color: 2, gate: 0.8 }
    },
    latin: {
      gain: 1.17, bpm: [90, 104], scale: ['harmonic', 'dorian', 'major'], room: 'club',
      band: { lead: ['trumpet', 'flute', 'mutet'], counter: ['brass'], comp: ['piano'], bass: ['upright', 'finger'], pad: ['strings'], arp: ['marimba'] },
        vol: { comp: 1.15, bass: 1.05, pad: 0.6, arp: 0.7 }, join: { arp: 0.05, comp: 0.4 }, n: { comp: 4 },
      maj: { a: ['I_IV V7_IV I_IV V7_IV I_IV V7_IV I_IV V7_I', 'Imaj7_VI7 ii7_V7 Imaj7_VI7 ii7_V7 Imaj7_VI7 ii7_V7 ii7_V7 I6', 'I ii7 V7 I I ii7 V7 I'],
        b: ['IV_V7 iii7_vi7 ii7_V7 I_I7 IV_V7 iii7_VI7 ii7 V7', 'vi7 ii7 V7 I vi7 ii7 V7 V7'] },
      min: { a: ['i_iv V7_i i_iv V7_i i_iv V7_i iv V7_i', 'i_VII VI_V7 i_VII VI_V7 i_VII VI_V7 iv_V7 i', 'i iv V7 i i iv V7 i'],
        b: ['VI_VII i VI_VII i iv_VII III_VI ii7b5 V7', 'iv i V7 i iv i V7 V7'] },
      drums: { lo: { shaker: 'x.4.x.4.x.4.x.4.', clave: '..x.x...x..x..x.' },
        on: [{ conga_mute: 'x.o...x.x.o...x.', conga_slap: '....x.......x...', conga_hi: '......xx......x.', conga_lo: '...............x', block_hi: 'x.x.xx.xx.xx.x.x',
        kick: '...x..x....x..x.' }, { conga_mute: 'x.o...x.x.o...x.', conga_slap: '....x.......x...', conga_hi: '......xx......xx', cowbell: 'X.x.x.x.X.x.x.xx',
        kick: 'x..x..x.x..x..x.' }], up: { guiro: 'x...o.o.x...o.o.', bongo_hi: 'x.o.x.oox.o.x.oo', bongo_lo: '.......x........' },
        fill: [{ kick: 'x..x..x.........', conga_hi: 'x..x..x.........', tom_hi: '........x.xx....', tom: '...........xx...', tom_lo: '.............xxx',
        cowbell: 'x.......x.......' }] },
      bass: ['- - . 5 - - 8 - . . . 5 - - >1 -', '- - . 5 . . 8 . 5 . . 5 - - >1 -'], comp: ['x.xx.x.x.xx.x.x.', 'x.x.xx.xx.xx.x.x'],
        arp: ['0.12.1.3.12.1.2.', '0.2.12.31.21.2.1'], pad: 'hold', gate: { comp: 0.7 },
      hook: ['..4-4-5-4--2--0-|..2-2-4-2--1--a-', '4--2--4-5--4--2-|1--2--4-2-------', '0-0-2-4---4-5-4-|2-2-1-0---------', '..0-2-4-7--5--4-|..5-4-2-4-------'],
        reply: ['..2-2-1-0--1--2-|1-----a-........', '4--4--2-1--1--2-|0-------........'],
        high: ['7---7-5---4-5---|4-----2-4-------', '4-5-7--7--8-7-5-|4--5--4-2-------'], tune: { harmony: 'thirds', color: 0.8, gate: 0.85, grace: 0.08 }
    },
    samba: {
      gain: 1.05, bpm: [98, 112], swing: 0.08, scale: ['dorian', 'major', 'major'], room: 'open',
      band: { lead: ['flute', 'whistle', 'panpipe'], counter: ['brass', 'marimba'], comp: ['uke', 'nylon'], bass: ['finger', 'upright'], pad: ['strings'],
        arp: ['nylon'] }, vol: { pad: 0.6, comp: 1.1 }, join: { arp: 0.05 },
      kit: { kick: 'surdo', snare: 'snare_brush' },
      maj: { a: ['I6 VI7 ii7 V7 I6 VI7 ii7 V7', 'I69 I69 ii7 V7 ii7 V7 I69 V7', 'Imaj7 #io7 ii7 V7 iii7 VI7 ii7 V7'],
        b: ['IVmaj7 iv6 iii7 VI7 ii7 V7 I6 V7', 'IVmaj7 V7 iii7 vi7 II7 II7 ii7 V7'] },
      min: { a: ['i7 iv7 V7 i7 i7 iv7 V7 i7', 'i7 i7 ii7b5 V7 ii7b5 V7 i7 V7'], b: ['iv7 VII7 IIImaj7 VImaj7 ii7b5 V7 i7 V7'] },
      drums: { lo: { shaker: 'x44xx44xx44xx44x', surdo_mute: 'o.......o.......' },
        on: [{ surdo_mute: 'x.......x.......', kick: '....X.......X..o', tamborim: 'x.x.xx.x.xx.x.x.', snare: '3x33x33x3x33x3x3' },
        { surdo_mute: 'x.......x.......', kick: '....X..o....X.oo', tamborim: 'x.xx.x.xx.x.xx.x', snare: 'x3x33x3xx3x33x3x', agogo_hi: 'x..x......x.x...',
        agogo_lo: '......x.x......x' }], up: { cuica: '......x.....x...|..x.......x.....', shaker: 'x.x.x.x.x.x.x.x.', tamb: 'x..xx..xx..xx..x' },
        fill: [{ kick: '....X.....X.X.X.', tamborim: 'xxx.xxx.xxx.xxxx', snare: 'x.xxx.xxx.xxxxxx' }] },
      bass: ['1 . . 1 5 . . 5 1 . . 1 5 . . >1', '1 . . 5 8 . . 5 1 . . 5 8 . > .'], comp: ['x.xx.x.xx.x.xx.x', 'x..xx.x..xx.x.x.'],
        arp: ['0.12.1.20.12.1.2', '0.21.2.30.21.2.1'], pad: 'hold', gate: { comp: 0.6, bass: 0.8 },
      hook: ['4-42..4-2-0-..2-|4-42..4-5-4-....', '..0-2-4-5-4-2-4-|..2-4-5-4-2-0---', '7--5--4-7--5--4-|2--4--5-4-------', '0-02..2-4-..4-5-|7--5--4-2-------'],
        reply: ['..2-1-0-..1-a-0-|1-1-..2-1-......', '5-54..2-4-42..1-|2-------........'],
        high: ['7-------5---4---|5--4--2-4-------', '4---5---7---8---|7--5--4-5-------'], tune: { harmony: 'thirds', color: 0.6, gate: 0.85 }
    },
    funk: {
      gain: 1.28, bpm: [96, 110], swing: 0.14, scale: ['dorian', 'dorian', 'mixolydian'], use: [1, 3, 4, 5, 7], room: 'room',
      band: { lead: ['saw', 'organ', 'brass'], counter: ['brass'], comp: ['clav'], pad: ['organ'], arp: ['mute'], bass: ['slap'] },
        kit: { snare: 'snare_tight', kick: 'kick' }, vol: { bass: 1.0, comp: 0.9, pad: 0.6, arp: 0.75 }, join: { arp: 0, pad: 0, comp: 0.5 }, n: { comp: 3, arp: 3 },
      maj: { a: ['I7 I7 I7 IV9 I7 I7 I7 IV9', 'I9 bVII9 IV9 I9 I9 bVII9 IV9 V9'], b: ['IV9 IV9 I7 I7 II7 II7 V9 V9', 'bIII bVII IV9 I7 bIII bVII V9 V9'],
        use: [1, 2, 3, 5, 6] },
      min: { a: ['i7 i7 i7 IV9 i7 i7 i7 IV9', 'i7 IV9 i7 IV9 i7 IV9 i7 V7#9'],
        b: ['IIImaj7 VII iv7 V7#9 IIImaj7 VII V7#9 V7#9', 'iv7 iv7 i7 i7 VImaj7 VII V7#9 V7#9'] },
      drums: { lo: { hat: 'x.4.x.4.x.4.x.4.', snap: '....x.......x...' },
        on: [{ kick: 'x.x....x..x..x..', snare: '....X..o.o..X..o', hat: 'x.x.x.x.x.x.x.xo' },
        { kick: 'x..x..x...x..x..', snare: '....X..o.o..X.o.', hat: 'x.xox.x.x.xox.x.', tamb: '....x.......x...' }],
        up: { hat: '.3.3.3.3.3.3.3.3', cowbell: 'x...x...x...x...', conga_hi: '...x..x....x..xx' },
        fill: [{ kick: 'x.x....x........', snare: '....X..xx.xxX.xx', hat: 'x.x.x.x.........' },
        { kick: 'x.....x...x.....', snare: '..x.x..x..x.xxxx', hat: 'x...x...x.......' }] },
      bass: ['1 . x 8 . x 7 8 . 1 . x 5 . 7 .', '1 . 1 . x 8 . 7 . 5 . 5 x 7 8 .'], comp: ['x..x.o.x..x.o.xx', 'o.xo.x.o.xo.x.x.'],
        arp: ['0.0.10.0.0.010.0', '.0.0.1.0.0.0.1.0'], pad: 'hold', gate: { comp: 0.5, arp: 0.45, bass: 0.75 },
      hook: ['0.0.2-.3-.2.0---|..0.2.3-4---3-2-', '5--4..3-2.3.....|0.0.2.3-2-0-....', '0-.0.2.0-..a0---|..0.2.0-3--2--0-', '3-3-..2-3-4-....|5-4-3-2-..0-....'],
        reply: ['..2-0-a-0-......|0.0.a.0-........', '4--3--2-0---....|..a-0-......0-..'],
        high: ['5---7-5---4-5---|4--3--2-3-------', '7--7--5-4---5---|3--4--3-2-......'], tune: { harmony: 'none', color: 0.4, gate: 0.7, grace: 0.2, slide: 0.15 }
    },
    disco: {
      gain: 0.99, bpm: [116, 126], scale: ['minor', 'dorian', 'major'], room: 'club', pump: 0.3,
      band: { lead: ['strings', 'saw', 'brass'], counter: ['strings', 'brass'], comp: ['mute', 'clav'], pad: ['strings', 'epiano'], arp: ['pulse', 'epiano'],
        bass: ['synthbass', 'finger'] }, kit: { kick: 'kick_hard', snare: 'clap' }, vol: { bass: 1.0, comp: 0.9, pad: 0.7, arp: 0.65 }, n: { arp: 3 },
      maj: { a: ['Imaj7 vi7 ii7 V7 Imaj7 vi7 ii7 V7', 'IVmaj7 iii7 ii7 V7 IVmaj7 iii7 ii7 V7', 'I V vi IV I V IV V'],
        b: ['IV V iii vi IV V I I', 'ii7 V7 Imaj7 vi7 ii7 V7 V7 V7'] },
      min: { a: ['i7 iv7 VII IIImaj7 VImaj7 iv7 V7 V7', 'i7 i7 VImaj7 VII i7 i7 VImaj7 VII', 'i7 VII VImaj7 V7 i7 VII VImaj7 V7'],
        b: ['VI VII i i VI VII III V7', 'iv7 VII7 IIImaj7 VImaj7 iv7 V7 i7 i7'] },
      drums: { lo: { hat: '..4...4...4...4.', tamb: '....o.......o...' },
        on: [{ kick: 'x...x...x...x...', hat: '4.o.4.o.4.o.4.o.', snare: '....x.......x...' },
        { kick: 'x...x...x...x...', hat: 'x4o4x4o4x4o4x4o4', snare: '....x.......x..o', tamb: 'x.x.x.x.x.x.x.x.' }],
        up: { shaker: 'x4x4x4x4x4x4x4x4', cowbell: '..x..x..x.x...x.', conga_hi: '......x..x....xx' },
        fill: [{ kick: 'x...x...x...x...', snare: '....x...x.x.xxxx', hat: '4.o.4.o.........' },
        { kick: 'x...x...x...x...', tom_hi: '........xx......', tom: '..........xx....', tom_lo: '............xxxx', snare: '....x...........' }] },
      bass: ['1 8 1 8 1 8 1 8', '1 8 1 8 1 8 5 >'], comp: ['x.xx.x.xx.xx.x.x', '..x.xx.x..x.xx.x'], arp: ['0.1.2.1.0.1.2.1.', '0120120120121212'], pad: 'hold',
        gate: { bass: 0.62, comp: 0.4, arp: 0.6 },
      hook: ['4---4-5-7---5-4-|2---4-5-4-------', '0-2-4-7-..7-5-4-|5-4-2-0-..0-2---', '7---7---5-4-5---|4---4---2-1-2---', '..4-4-4-5---4---|..2-2-2-4---2---'],
        reply: ['2---1-2-0---a---|1---2-1-........', '..4-5-4-2---0---|1-2-4-2-1---....'],
        high: ['7-------8---7---|5---4---5-------', '4---7---9---8---|7-----5-7-------'], tune: { harmony: 'octave', color: 0.8, gate: 0.9 }
    },
    spooky: {
      gain: 1.08, bpm: [94, 114], scale: ['harmonic', 'harmonic', 'hungarian', 'minor'], room: 'church',
      band: { lead: ['theremin', 'celesta', 'clarinet', 'musicbox'], counter: ['musicbox', 'violin', 'bassoon'], comp: ['harpsichord', 'pizz'], pad: ['ooh', 'pipes'],
        arp: ['celesta', 'pizz'], bass: ['pizz', 'bassoon'] }, vol: { pad: 0.95, bass: 1.15, comp: 0.85 }, join: { arp: 0.1, bass: 0.25 },
      kit: { kick: 'kick_soft', snare: 'snare_brush' },
      maj: { a: ['I bVI I V7 I bVI bII V7'], b: ['bVI bVI I I bII bII V7 V7'] },
      min: { a: ['i i VI V7 i i VI V7', 'i VI bII V7 i VI bII V7', 'i #ivo i V7 i iv bII V7', 'i iv i V7 i iv V7 i'],
        b: ['iv i V7 i iv i II7 V7', 'VI III iv V7 VI III bII V7'] },
      drums: { lo: { triangle_mute: 'x.......x.......', block_lo: '......o.......o.' },
        on: [{ kick: 'x.......x.......', snap: '....x.......x...', block_lo: 'x...x.x.x...x.xx', shaker: '..4...4...4...4.' },
        { kick: 'x.....x.x.......', snare: '....x.......x...', block_hi: '..x..x....x..x..', sleigh: 'x...x...x...x...' }],
        up: { tamb: '..x...x...x...x.', block_hi: '.......o......oo' },
        fill: [{ kick: 'x...............', block_hi: 'x.x.x...........', block_lo: '......x.x.x.x...', snare: '............xxxx' }] },
      bass: ['1 . 5, . 1 . #4, .', '1 . 1 . 5, . 5, >'], comp: ['....x.......x...', '..x...x...x...x.'], arp: ['0.1.2.1.0.1.3.1.', '0.2.1.3.2.4.3.1.'], pad: 'hold',
        gate: { bass: 0.6, comp: 0.5 },
      hook: ['0.2.4.2.5---4---|0.2.4.2.a-------', '4---5-4-2---0---|a---0-1-a-------', '7-------5---4---|5-----2-4-------', '0-a-0-2-1---....|2-1-2-4-2-------'],
        reply: ['2-1-0-a-0---....|1-0-a-c-a-------', '4-----2-1-0-1---|a-------........'],
        high: ['7---8-7-5---4---|5---4-2-4-------', '9-------7---8---|7-----5-4-------'], tune: { color: 1.2, slide: 0.35, gate: 0.85, grace: 0.12, harmony: 'none' }
    },
    western: {
      gain: 1.14, bpm: [106, 124], scale: ['minor', 'dorian', 'major'], room: 'open', echo: [0.5, 0.16],
      band: { lead: ['whistle', 'harmonica', 'twang', 'trumpet'], counter: ['twang', 'fiddle'], comp: ['steel', 'steel', 'honky'], pad: ['choir'], arp: ['banjo'],
        bass: ['upright'] }, vol: { pad: 0.85, comp: 1.0, arp: 0.85 }, join: { arp: 0.35, comp: 0.1, pad: 0 },
      maj: { a: ['I I IV I V IV I V', 'I V I I IV I V I', 'I I V V IV I V I'], b: ['IV I V I IV I II7 V', 'vi vi IV IV I V I V'] },
      min: { a: ['i i VII VII VI VI V V', 'i VII i i III VII i i', 'i VI III VII i VI VII i'], b: ['III VII i VI iv i V V', 'VI VII i i VI VII III V'] },
      drums: { lo: { hoof: 'x.xxx.xxx.xxx.xx' }, on: [{ kick: 'x...x...x...x...', snare_brush: '..xx..xx..xx..xx', hoof: 'x.oox.oox.oox.oo' },
        { kick: 'x...x...x...x...', snare: '....x.......x...', snare_brush: '..xx..xx..xx..xx', tamb: '..x...x...x...x.' }],
        up: { whip: 'x...............|................|................|................', rim: '......x.......x.', tamb: 'x...x...x...x...' },
        fill: [{ kick: 'x...x...x...x...', snare: 'x.xxx.xxx.xxxxxx', hoof: 'x.oox.oo........' }] },
      bass: ['1 . . . 5, . . .', '1 . . . 5, . 5, >'], comp: ['x...d.u.x...d.u.', '....d.u.....d.uu'], arp: ['0213021302130213', '0212032102120321'], pad: 'hold',
        gate: { comp: 0.8 },
      hook: ['0-0-4-----------|5-4-2-4---------', '4-------2-0-----|1-2-4-1---------', '0---2-4-7-------|5-4-5-2-4-------', '4-5-4-2-0-2-4---|5-4-2-4-1-------'],
        reply: ['4-----2-1-------|2-1-0-a-0-------', '2-2-4-----2-1---|a---1---0-------'],
        high: ['7-----------5-4-|5-------4-2-----', '7---8---7---5---|4-------5---2---'], tune: { slide: 0.3, color: 1.5, harmony: 'thirds', grace: 0.08 }
    },
    surf: {
      gain: 0.93, bpm: [148, 166], scale: ['minor', 'harmonic', 'major'], room: 'spring',
      band: { lead: ['twang'], counter: ['organ', 'saw'], comp: ['organ', 'steel'], pad: ['ooh'], arp: ['mute'], bass: ['finger'] },
        vol: { pad: 0.6, comp: 0.7, lead: 1.0, arp: 0.7 }, join: { arp: 0, comp: 0.5 }, send: { lead: 0.4, comp: 0.25 }, n: { arp: 3 },
      maj: { a: ['I I IV I V IV I V7', 'I vi IV V I vi IV V', 'I I vi vi IV IV V V'], b: ['IV IV I I IV IV V V', 'vi vi IV IV II7 II7 V7 V7'] },
      min: { a: ['i i VII VII VI VI V V', 'i iv i V i iv V i', 'i i VI VI iv iv V V'], b: ['iv iv i i VI VI V V', 'III VII i i VI VII V V'] },
      drums: { lo: { hat: 'x.x.x.x.x.x.x.x.', tom_lo: 'o.......o.......' },
        on: [{ kick: 'x.......x.x.....', snare: '....x.x.....x...', ride: 'x.x.x.x.x.x.x.x.' },
        { kick: 'x.......x.x.....', snare: '....x.x.....x.x.', hat: 'x.o.x.o.x.o.x.o.', tom_lo: 'x.......x.......' }],
        up: { tamb: '....x.......x...', crash: 'x...............|................|................|................' },
        fill: [{ kick: 'x...x...x...x...', tom_hi: 'xxxx............', tom: '....xxxx........', tom_lo: '........xxxx....', snare: '............xxxx' },
        { kick: 'x...x...x...x...', snare: 'xxxxxxxxxxxxxxxx' }] },
      bass: ['1 1 1 1 1 1 1 1', '1 1 5 5 8 8 5 5'], comp: ['..x...x...x...x.', 'x---..x---..x---'], arp: ['0.0.1.0.2.0.1.0.', '0000111122221111'], pad: 'hold',
        gate: { bass: 0.8, arp: 0.5, comp: 0.6 },
      hook: ['0-0-1-2-4---2-1-|0-------........', '4---4-5-4-2-1---|2---2-4-2-1-0---', '7-5-4-5-4-2-4---|2-1-2-1-a-------', '0-2-4-..0-2-4-..|5-4-2-1-2-------'],
        reply: ['2---2-1-0-a-0---|1-------........', '4-4-2-2-1-1-0---|a-------........'],
        high: ['7---------------|8---7---5---7---', '4-------7-------|5---4---2---4---'], tune: { tremolo: 0.5, slide: 0.2, color: 1.5, harmony: 'none', gate: 0.9 }
    },
    swing: {
      gain: 1.11, bpm: [136, 168], swing: 0.33, on: 8, scale: ['minor', 'major', 'major'], room: 'club',
      band: { lead: ['clarinet', 'mutet', 'trumpet', 'vibes'], counter: ['brass', 'bone'], comp: ['piano'], bass: ['upright'], pad: ['clarinet'], arp: ['vibes'] },
        vol: { bass: 1.1, pad: 0.5, comp: 1.0, arp: 0.7 }, join: { bass: 0.2, pad: 0, arp: 0.1 }, n: { pad: 3 },
      maj: { a: ['I6 vi7 ii7 V7 I6 vi7 ii7 V7', 'I6 I7 IV6 iv6 I6_vi7 ii7_V7 I6 V7', 'I6 I6 II7 II7 ii7 V7 I6 V7'],
        b: ['III7 III7 VI7 VI7 II7 II7 V7 V7', 'IV6 #ivo7 I6/5 VI7 II7 II7 ii7 V7'] },
      min: { a: ['i6 i6 ii7b5 V7 i6 i6 ii7b5_V7 i6', 'i6 iv6 i6 V7 i6 iv6 ii7b5_V7 i6'], b: ['iv6 iv6 i6 i6 II7 II7 V7 V7', 'III VI ii7b5 V7 i6 II7 V7 V7'] },
      drums: { lo: { brush: 'x...x...x...x...', snap: '....x.......x...' },
        on: [{ ride: 'x...x.4.x...x.4.', hat_foot: '....x.......x...', kick_soft: '4...4...4...4...', snare_brush: '..........o.....' },
        { ride: 'X...X.x.X...X.x.', hat_foot: '....x.......x...', kick_soft: 'x...4...4..x4...', snare: '......o.......o.' }],
        up: { snare: '..o.......o..o..', crash: 'x...............|................|................|................' },
        fill: [{ kick_soft: 'x...x...x...x...', snare: 'x..xx..xx..xxxxx' }, { kick_soft: 'x.........x.....', snare: '..x.x..x....x.x.', tom: '........x.......' }] },
      walk: true, bass: ['1 3 5 6', '1 2 3 >', '8 7 5 3', '1 5 3 >', '1 3 5 >', '8 6 5 >'], comp: ['x.....x.........', '......x.......x.', 'x.....x.....x...'],
        arp: ['0...1.2...1.....', '..0.1...2.1.....'], pad: 'hold', gate: { comp: 0.6, bass: 0.95 },
      hook: ['..4-5-4-2-0-..2-|4---2-4-........', '7-..5-..4-2-4---|..2-4-5-4-2-0---', '0-..0-2-4---..5-|4-2-1-2-0-------', '4-4-..5-4-..2-..|1-1-..2-1-......'],
        reply: ['..2-..1-0-a-0---|1-..1-..2-......', '5-4-2-..4-2-1---|..1-2-..1-......'],
        high: ['7---....5-7-8---|7-5-4---5-......', '9---7-8-7---5---|4-5-4-2-4-......'],
        tune: { harmony: 'thirds', color: 0.35, gate: 0.85, grace: 0.15, chroma: 0.25 }
    },
    reggae: {
      gain: 1.14, bpm: [70, 82], swing: 0.22, scale: ['minor', 'dorian', 'major', 'major'], room: 'plate', echo: [0.75, 0.34],
      band: { lead: ['melodica', 'bone', 'brass'], counter: ['brass', 'organ'], comp: ['mute', 'piano'], pad: ['organ'], arp: ['organ'], bass: ['finger', 'sub'] },
        kit: { snare: 'rim' }, vol: { bass: 1.15, comp: 1.15, arp: 0.55, pad: 0.5 }, join: { comp: 0.15, bass: 0.3, arp: 0.5 }, n: { comp: 3, arp: 3 },
        send: { comp: 0.25 },
      maj: { a: ['I V vi IV I V vi IV', 'I IV I IV I IV V V', 'I ii I ii I ii IV V'], b: ['IV V I vi IV V I I', 'vi iii IV I vi iii IV V'] },
      min: { a: ['i iv i iv i iv i iv', 'i VII i VII i VII VI VII', 'i VI VII i i VI VII i'], b: ['VI VII i i VI VII V V', 'III VII iv i III VII V V'] },
      drums: { lo: { hat: '4.x.4.x.4.x.4.x.', shaker: '..x...x...x...x.' },
        on: [{ kick: '....X.......X...', snare: '....x.......x...', hat: 'x.x.x.xxx.x.x.x.' },
        { kick: 'x...X...x...X...', snare: '....x..o....x.o.', hat: 'x.xxx.x.x.xxx.xo' }],
        up: { bongo_hi: 'x..x..x...x.x...', bongo_lo: '......x.......xx', tamb: '....x.......x...' },
        fill: [{ kick: '....X.......X...', snare_tight: '......x.xx..x.xx', tom: '........x.......', hat: 'x.x.x...........' }] },
      bass: ['1 - . 1 3 - 5 - . . 5 - 3 - 1 .', '. . 1 - 1 - 3 - 5 - - - 3 - 1 .'], comp: ['..x...x...x...x.', '..x...x...x...xx'],
        arp: ['.0.0.1.0.0.0.1.0', '.0.1.2.1.0.1.2.1'], pad: 'hold', gate: { comp: 0.5, arp: 0.5 },
      hook: ['....0-2-4---2---|....2-1-0-------', '4--2--0-........|5--4--2-........', '0-..0-2-..4---..|2-..1-0-..a---..'],
        reply: ['....2-1-2---1---|a-------........', '..0-..1-2---....|1---a---........'],
        high: ['7-----5-4-------|5-----4-2-------', '4---5---7-------|5---4---5-------'], tune: { harmony: 'thirds', color: 1.0, slide: 0.12, gate: 0.85 }
    },
    synthwave: {
      gain: 0.84, bpm: [96, 114], scale: ['minor', 'minor', 'dorian', 'major'], room: 'plate', echo: [0.75, 0.30], pump: 0.4,
      band: { lead: ['saw', 'square', 'supersaw'], counter: ['fm', 'square'], pad: ['supersaw', 'pad'], arp: ['saw', 'pulse', 'fm'], comp: ['fm'],
        bass: ['synthbass'] }, kit: { kick: 'kick_hard', snare: 'snare_fat' }, vol: { pad: 0.95, arp: 0.75, bass: 0.95, comp: 0.7 }, join: { arp: 0.15 },
      maj: { a: ['I V vi IV I V vi IV', 'vi IV I V vi IV I V', 'I I vi vi IV IV V V'], b: ['IV V vi iii IV V I I', 'ii IV vi V ii IV V V'] },
      min: { a: ['i VI III VII i VI III VII', 'i i VI VI III III VII VII', 'i VII VI VI i VII VI V'], b: ['VI VII i i VI VII III VII', 'iv VI VII i iv VI V V'] },
      drums: { lo: { hat: '4.4.4.4.4.4.4.4.' }, on: [{ kick: 'x.......x.......', snare: '....x.......x...', hat: 'x.4.x.4.x.4.x.4.' },
        { kick: 'x...x...x...x...', snare: '....x.......x...', hat: 'x.o.x.o.x.o.x.o.' }],
        up: { hat: '.3.3.3.3.3.3.3.3', tamb: '....x.......x...', clap: '....o.......o...' },
        fill: [{ kick: 'x.......x.......', snare: '....x...........', tom_hi: '......xx........', tom: '........xx.x....', tom_lo: '............x.xx' }] },
      bass: ['1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1', '1 . 1 1 8 . 1 1 1 . 1 1 8 . 7 5'], comp: ['x--x--x---------', 'x-----x-----x---'],
        arp: ['0123210301232103', '0213021302130213'], pad: 'hold', gate: { bass: 0.7, arp: 0.6 },
      hook: ['0-------2---4---|5-----4-2-------', '4-----2-4-----5-|7-------4-------', '7---5-4---2-4---|5---4-2---1-2---', '0--0--2-4-------|4--4--5-7-------'],
        reply: ['2-----1-0-------|1-------a-------', '4---2---1---2---|0---------------'],
        high: ['7-------9---8---|7-----5-7-------', '9---8-7---5-7---|8-------7-------'], tune: { slide: 0.35, color: 1.0, harmony: 'thirds' }
    },
    folk: {
      gain: 1.4, bpm: [96, 116], scale: ['dorian', 'major', 'major'], use: [1, 2, 3, 5, 6], room: 'room',
      band: { lead: ['fiddle', 'flute', 'harmonica', 'whistle'], counter: ['mandolin', 'clarinet'], comp: ['steel'], arp: ['nylon', 'banjo'], pad: ['ooh', 'strings'],
        bass: ['upright'] }, kit: { kick: 'stomp', snare: 'clap' }, vol: { pad: 0.7, comp: 1.0, arp: 0.95 }, join: { arp: 0, comp: 0.4 }, min_use: [1, 3, 4, 5, 7],
      maj: { a: ['I V vi IV I V IV I', 'I IV I V I IV V I', 'I I IV I I V IV I'], b: ['IV I V vi IV I V V', 'vi IV I V vi IV V V'] },
      min: { a: ['i VII VI VII i VII VI VII', 'i III VII i i III VII i'], b: ['III VII i i VI III VII VII', 'VI III VII i VI III VII V'] },
      drums: { lo: { shaker: 'x.4.x.4.x.4.x.4.' }, on: [{ kick: 'x.......x.......', snare: '....x.......x...', tamb: '4.4.x.4.4.4.x.4.' },
        { kick: 'x.....x.x.....x.', snare: '....x.......x...', tamb: 'x.4.x.4.x.4.x.44' }], up: { shaker: '4444444444444444', rim: '......x...x.....' },
        fill: [{ kick: 'x...x...x...x...', snare: '....x...x...x.xx', tamb: 'x.x.x.x.xxxxxxxx' }] },
      bass: ['1 . . . 5, . . .', '1 . . 1 5, . . >'], comp: ['d...d.u...u.d.u.', 'd...d.u.d.u.d.uu'], arp: ['0.2.1.3.0.2.1.3.', '0.213.2.0.213.21'], pad: 'hold',
      hook: ['0-1-2---3---2-1-|2---1-0-1-------', '3-4-5---4-3-2---|1-2-3---2-------', '0---0-1-2-3-2---|4-3-2-1-2-------', '3---2-3-5-------|4-3-2-1-0---1---'],
        reply: ['2-1-0---a---0-1-|0-------........', '4---3-2-1---2---|1-------........'],
        high: ['5-----4-3-------|4---3-2-3-------', '3---5---6---5---|4-3-2---3-------'], tune: { harmony: 'thirds', color: 1.5, grace: 0.2, pickup: 0.7 }
    },
    celtic: {
      gain: 1.1, bpm: [108, 122], beats: 2, div: 6, scale: ['dorian', 'dorian', 'mixolydian', 'major'], room: 'hall',
      band: { lead: ['tinwhistle', 'fiddle', 'flute'], counter: ['fiddle', 'flute'], comp: ['steel'], arp: ['harp'], pad: ['hurdy', 'strings'],
        bass: ['upright', 'cello'] }, vol: { pad: 0.6, comp: 0.95, arp: 0.9, lead: 0.95 }, join: { arp: 0, comp: 0.4 }, n: { pad: 3 },
      maj: { a: ['I I IV V I I V I', 'I bVII I bVII I bVII V I', 'I V IV I I V V I'], b: ['IV I V I IV I V I', 'vi V IV I vi V V I'] },
      min: { a: ['i VII i VII i VII v i', 'i i VII VII i i VII i', 'i VII III VII i VII v i'], b: ['III VII i VII III VII v i', 'i III VII i IV VII v i'] },
      drums: { lo: { bodhran_tap: 'x...o.x...o.' }, on: [{ bodhran: 'x.....x.....', bodhran_tap: '..o.x...o.x.' },
        { bodhran: 'x...x.x...x.', bodhran_tap: '..x...o.x.oo', tamb: 'x.....x.....' }], up: { stomp: 'x.....x.....', clap: '......o.....', shaker: 'x.4.4.x.4.4.' },
        fill: [{ bodhran: 'x..x..x.x.x.', bodhran_tap: '.oo.ooxoxoxo' }] },
      bass: ['1 . . 5, . .', '1 . 1 5, . 5,'], comp: ['d---u-d---u-', 'd-d-u-d-d-u-'], arp: ['0-1-2-3-2-1-', '0-2-1-2-3-2-'], pad: 'hold',
      hook: ['4-2-0-2-4-5-|4-2-1-a-1-2-', '0-0-2-4-2-4-|5-4-2-1-2-a-', '7-5-4-5-4-2-|4-2-1-2---1-', '0-2-4-7---5-|4-5-4-2-1-2-'],
        reply: ['4-2-0-2-1-0-|a-0-1-0-----', '5-4-2-4-2-1-|2-1-a-0-----'],
        high: ['7---7-8-7-5-|4-5-7-5---4-', '9-8-7-8-7-5-|7-5-4-5-----', '7-4-7-8-5-8-|9-8-7-5-4-5-'],
        tune: { grace: 0.35, color: 1.5, harmony: 'none', pickup: 0.8, dense: 1 }
    },
    eastasian: {
      gain: 1.07, bpm: [74, 96], scale: ['in', 'hirajoshi', 'yo', 'penta'], room: 'hall', echo: [1, 0.12],
      band: { lead: ['shaku', 'erhu', 'koto', 'flute'], counter: ['koto', 'shaku'], arp: ['koto', 'harp'], pad: ['halo', 'strings'], bass: ['cello', 'koto'],
        comp: ['koto'] }, vol: { pad: 0.8, arp: 0.95, comp: 0.8, bass: 0.9 }, join: { arp: 0, comp: 0.5 }, n: { pad: 3, arp: 3 }, kit: { kick: 'taiko' },
      maj: { a: ['I5 I5 IV5 V5 I5 I5 V5 I5', 'I5 IV5 I5 V5 I5 IV5 V5 I5', 'Isus2 Isus2 IVsus2 IVsus2 Isus2 Isus2 V5 I5'],
        b: ['IV5 IV5 I5 I5 ii5 ii5 V5 V5', 'vi5 V5 IV5 I5 vi5 V5 IV5 V5'] },
      min: { a: ['i5 i5 iv5 i5 i5 i5 v5 i5', 'i5 VI i5 v5 i5 VI v5 i5'], b: ['VI VI i5 i5 iv5 iv5 v5 v5', 'iv5 i5 VI v5 iv5 i5 v5 v5'] },
      drums: { lo: { block_lo: 'x...........x...', zill: '........o.......|................' },
        on: [{ kick: 'x.......x.x.....', taiko_rim: '......x.......x.', block_lo: '....x.......x...' },
        { kick: 'x..x..x.x...x...', taiko_rim: '..x..x....x..xxx', block_hi: '....x.......x...' }],
        up: { shaker: '..x...x...x...x.', gong: 'x...............|................|................|................', block_hi: 'x.....x...x.....' },
        fill: [{ kick: 'x...x...x.x.xxxx', taiko_rim: '..x...x..x.x....' }, { kick: 'x.......x...x.xx', block_hi: 'x...x..x.x.xxxxx' }] },
      bass: ['1 - - - . . 5 -', '1 - - 5 - - 1 -'], comp: ['x.......x-----..', 'x-----x-----....'], arp: ['0.1.2.1.3.2.1.2.', '0..1..2.3...2.1.'], pad: 'hold',
      hook: ['0-----1-2---3---|4-3-2-1-2-------', '3---4-3-2-1-0---|1-------........', '5-----4-3-------|2-3-4-3-2-1-0---', '0-1-3-------2-1-|0---a---0-------'],
        reply: ['2---1---0-a-0---|1-----0-........', '3-2-1---2-1-0---|a-------0-------'],
        high: ['5---6---5---4---|3-------4-3-2---', '7-------6-5-4---|5-----4-3-------'], tune: { grace: 0.35, slide: 0.3, color: 3, harmony: 'fourths' }
    },
    desert: {
      gain: 1.37, bpm: [92, 110], scale: ['byzantine', 'hijaz', 'hijaz'], room: 'open', echo: [0.75, 0.14],
      band: { lead: ['ney', 'oud', 'violin', 'shawm'], counter: ['violin', 'oud'], comp: ['oud'], arp: ['oud', 'koto'], pad: ['strings', 'hurdy'],
        bass: ['cello', 'finger'] }, vol: { pad: 0.7, arp: 0.85, bass: 0.95, comp: 0.8 }, join: { arp: 0.1 }, n: { pad: 3, arp: 3, comp: 3 },
      maj: { a: ['I5 I5 bII I5 I5 I5 bII I5', 'I I iv I I I bvii I', 'I bII bvii I I bII bvii I'], b: ['iv iv I I bII bII bvii I', 'bII bII I5 I5 iv bvii bII I'] },
      min: { a: ['i5 i5 bII i5'], b: ['iv iv i i bII bII i i'] },
      drums: { lo: { tamb: '4...x.4.4...x...', dum: 'o.......o.......' },
        on: [{ dum: 'x.......x.......', tek: '..x...x.....x...', ka: '...o.o...o.o..oo', tamb: 'x.4.x.4.x.4.x.4.' },
        { dum: 'x.x.....x.......', tek: '....x.....x.x...', ka: '...o.o.o.o.o..oo', tamb: 'x44xx44xx44xx44x' }],
        up: { zill: 'x...x...x...x...', clap: '......o.....o...' }, fill: [{ dum: 'x.......x.x.....', tek: '..x.xx.x...xxxxx' },
        { dum: 'x..x..x.........', tek: '.xx.xx.xxxxrxxxr' }] },
      bass: ['1 - - . 1 . 5, .', '1 . 1 - 5, - 1 .'], comp: ['x.......x...x...', 'x..x..x.x...x.x.'], arp: ['0.0.1.0.2.0.1.0.', '0.012.100.012.10'], pad: 'hold',
      hook: ['0-1-2-1-0---a---|0-1-2-3-2-1-0---', '4---3-2-3-2-1-0-|1-2-1-0---------', '0---0-1-2---2-3-|4-3-2-1-2-------', '7---5-4-5-4-3-4-|2-3-2-1-0-------'],
        reply: ['2-1-0-1-0-a-0---|1---0---........', '3-2-1-2-1-0-1---|0-------........'],
        high: ['4-----5-4-3-4---|5-6-7---5-4-----', '7---8-7-5---4---|5-4-3-2-3-------'], tune: { grace: 0.4, slide: 0.15, color: 1.4, harmony: 'none' }
    },
    waltz: {
      gain: 1.15, bpm: [138, 172], beats: 3, div: 4, scale: ['harmonic', 'major', 'major'], room: 'hall',
      band: { lead: ['violin', 'clarinet', 'accordion', 'celesta'], counter: ['cello', 'flute'], comp: ['accordion', 'pizz'], pad: ['strings'],
        bass: ['upright', 'cello'], arp: ['celesta', 'harp'] }, vol: { pad: 0.8, comp: 0.75, arp: 0.7 }, join: { arp: 0.05, bass: 0.3, comp: 0.35 }, n: { comp: 3 },
      maj: { a: ['I I V7 V7 V7 V7 I I', 'I vi ii V7 I vi V7 I', 'I I6 ii7 ii7 V7 V7 I V7'], b: ['IV IV I I II7 II7 V7 V7', 'vi vi iii iii IV I II7 V7'] },
      min: { a: ['i i iv i V7 V7 i V7', 'i i V7 V7 V7 V7 i i'], b: ['VI VI III III iv i V7 V7', 'iv iv i i II7 II7 V7 V7'] },
      drums: { lo: { triangle: 'x...........|............' }, on: [{ kick_soft: 'x...........', snare_brush: '....x...x...' },
        { kick_soft: 'x...........', snare_brush: '....x...x.oo', tamb: '....4...4...', crash: 'o...........|............|............|............' }],
        up: { triangle_mute: '....x...x...', sleigh: 'x...........' }, fill: [{ kick_soft: 'x...x...x...', snare_brush: '....x.xxx.xx' }] },
      bass: ['1 . . | 5, . .', '1 . . | 3 . .'], comp: ['....x...x...', '....x...x...'], arp: ['0-1-2-3-2-1-', '..1-2-..2-1-'], pad: 'hold',
        gate: { comp: 0.5, bass: 0.9 },
      hook: ['4-------2---|4-------2---', '0---2---4---|7-------5---', '4-5-4-2-4---|2-------0---', '7-----5-4---|5-----4-2---'],
        reply: ['2-------1---|0-------a---', '5---4---2---|1-----------', '1---2---4---|2-----------'],
        high: ['7-------8---|9-------7---', '9---8---7---|8---7---5---', '4---7---9---|8-----------'], tune: { harmony: 'sixths', color: 1.4, grace: 0.12, long: 1 }
    },
    tango: {
      gain: 1.24, bpm: [112, 126], scale: ['harmonic', 'harmonic', 'minor'], room: 'club',
      band: { lead: ['accordion', 'violin'], counter: ['violin', 'cello'], comp: ['piano', 'accordion'], pad: ['strings'], bass: ['upright'], arp: ['pizz'] },
        vol: { comp: 1.05, bass: 1.1, pad: 0.6 }, join: { arp: 0.1, bass: 0.25, comp: 0.3 }, n: { comp: 3 },
      maj: { a: ['I I V7 V7 V7 V7 I I'], b: ['iv iv I I II7 II7 V7 V7'] },
      min: { a: ['i i V7 V7 V7 V7 i i', 'i i7 iv iv V7 V7 i V7', 'i VI ii7b5 V7 i VI V7 i'],
        b: ['iv iv i i V7 V7 i i', 'III VII V7 i iv i V7 V7', 'VI VI III III ii7b5 V7 i V7'] },
      drums: { lo: { rim: 'x..x..x.x..x..x.', brush: 'x...x...x...x...' },
        on: [{ kick_soft: 'x...x...x...x...', rim: '......x.......xx' }, { kick_soft: 'x..x..x.x..x..x.', rim: 'x..x..x.x..x..x.', castanet: '..........x.xxx.' }],
        up: { castanet: 'x..xxx..x..xxx..', snare_march: '............oooo' },
        fill: [{ kick_soft: 'x..x..x.........', rim: 'x..x..x.x.......', snare_march: '........oooxxxxX' }] },
      bass: ['1 . 1 . 5, . 1 .', '1 . . 1 . . 5, . 1 . . 1 . . > .'], comp: ['X...x...X...x...', 'x..x..x.x..x..x.'], arp: ['0...1...2...1...', '0..1..2.0..1..2.'],
        pad: 'hold', gate: { bass: 0.6, comp: 0.4, arp: 0.5 },
      hook: ['4-4-4-2-5---4---|2-2-2-0-4-------', '..0-2-4-7---5-4-|..4-5-4-2-------', '0--1--2-4-------|5--4--2-1-------', '7---5-4-5-4-2---|4---2-1-2-1-a---'],
        reply: ['2-1-0-a-0---....|1-1-0-a-1-------', '..4-2-1-0---a---|0-------........'],
        high: ['7-------5-4-2---|4-------2-1-a---', '4---5---7-----8-|7---5---4-------'], tune: { slide: 0.25, grace: 0.2, color: 1.2, gate: 0.8, harmony: 'sixths' }
    },
    jungle: {
      gain: 1.05, bpm: [162, 172], scale: ['minor', 'dorian', 'dorian', 'major'], room: 'plate', echo: [0.75, 0.26],
      band: { lead: ['vibes', 'flute', 'epiano', 'ooh'], counter: ['fm', 'halo'], pad: ['pad', 'halo'], arp: ['epiano', 'vibes'], comp: ['epiano'],
        bass: ['reese', 'sub'] }, kit: { snare: 'snare_tight', kick: 'kick' }, vol: { bass: 1.0, pad: 1.0, arp: 0.8, comp: 0.7 }, join: { arp: 0.1, comp: 0.6 },
      maj: { a: ['Imaj9 Imaj9 vi9 vi9 IVmaj7 IVmaj7 V9sus4 V9sus4', 'IVmaj7 IVmaj7 iii7 iii7 vi9 vi9 V9sus4 V9sus4'],
        b: ['ii9 ii9 V13 V13 iii7 iii7 vi9 vi9', 'IVmaj7 V Imaj9 Imaj9 IVmaj7 V vi9 vi9'] },
      min: { a: ['i9 i9 VImaj7 VImaj7 iv9 iv9 VII VII', 'i9 i9 iv9 iv9 VImaj7 VImaj7 v7 v7', 'i9 i9 IIImaj7 IIImaj7 VImaj7 VImaj7 VII VII'],
        b: ['VImaj7 VImaj7 VII VII i9 i9 IIImaj7 IIImaj7', 'iv9 iv9 v7 v7 VImaj7 VImaj7 VII VII'] },
      drums: { lo: { shaker: 'x.4.x.4.x.4.x.4.', rim: '....o.......o...' },
        on: [{ kick: 'x.........x.....', snare: '....X..o.o..X..o', hat: 'x.x.x.x.x.x.x.x.' },
        { kick: 'x.x.......xx....|x.........x..x..', snare: '....X..o.o..X.o.|....X.oo.o.xX..o', ride: 'x.x.x.x.x.x.x.x.' }],
        up: { hat: '.3.3.3.3.3.3.3.3', conga_hi: '..x..x..x..x..xx', shaker: '4444444444444444' },
        fill: [{ kick: 'x.x.......x.....', snare: '....X..xX.xxX.xx' }, { kick: 'x.....x...x.....', snare: '..x.X..x..X.xrxr' }] },
      bass: ['1 - - - - - . . . . 1 - 5 - - -', '1 - - . . 1 - - . . 8 - - - 7 -'], comp: ['x-----..........|......x---......', 'x-----x---......|................'],
        arp: ['0..1..2...3..1..', '0.1..2.3..2.1...'], pad: 'hold',
      hook: ['4-------------5-|4-----2---------', '0---2---4-------|5-----4---2-----', '7-------5---4---|2---------------'],
        reply: ['2---1---0-------|1---------------', '..4---2---1-----|2---------......'],
        high: ['7-------9-------|8-----7---5-----', '4---7---8-------|7-----5---------'], tune: { color: 0.2, harmony: 'none', long: 1 }
    },
    ambient: {
      gain: 1.08, bpm: [58, 70], scale: ['dorian', 'major', 'lydian'], use: [1, 2, 3, 5, 6], min_use: [1, 3, 4, 5, 7], room: 'church', echo: [1.5, 0.28],
      band: { lead: ['flute', 'ooh', 'cello', 'halo'], counter: ['halo', 'harp'], pad: ['pad', 'choir', 'halo'], arp: ['harp', 'kalimba', 'celesta'],
        bass: ['sub', 'cello'], comp: ['epiano'] }, vol: { pad: 1.35, arp: 0.95, bass: 0.7, comp: 0.7, lead: 0.85 }, join: { arp: 0, lead: 0.6, bass: 0.3 },
      maj: { a: ['Imaj9 Imaj9 IVmaj9 IVmaj9 Imaj9 Imaj9 vi9 IVmaj9', 'Iadd9 V/7 vi7 IVmaj7 Iadd9 V/7 vi7 IVmaj7'],
        b: ['vi9 vi9 IVmaj9 IVmaj9 ii9 ii9 V9sus4 V9sus4', 'IVmaj9 IVmaj9 iii7 iii7 IVmaj9 IVmaj9 V9sus4 V9sus4'] },
      min: { a: ['i9 i9 VImaj7 VImaj7 i9 i9 IIImaj7 VII', 'i9 iv9 i9 iv9 VImaj7 VImaj7 VII VII'], b: ['VImaj7 VImaj7 VII VII i9 i9 iv9 iv9'] },
      drums: { lo: { }, on: [{ kick_soft: '5.......5.......', shaker: '....3.......3...' },
        { kick_soft: '5.......5.......', shaker: '..3...3...3...3.', zill: '........3.......|................' }],
        up: { shaker: '4.3.4.3.4.3.4.3.', rim: '......3.......3.' }, fill: [{ swell: 'x...............' }] },
      bass: ['1 - - - - - - -', '1 - - - 5 - - -'], comp: ['x-------........', 'x---------......'], arp: ['0...2.3...1.4...', '..0..2..3..1..4.'], pad: 'hold',
      hook: ['3-------------2-|1-------2-------', '0-------1---3---|2---------------', '5-----------4---|3-------........'],
        reply: ['2---------1-----|0---------......', '3-------1-------|2---------......'],
        high: ['5-------6-------|5-----------3---', '7-----------5---|6-------5-------'], tune: { color: 0.3, harmony: 'none', long: 1, slide: 0.1 }
    },
    toybox: {
      gain: 1.48, bpm: [112, 132], scale: ['harmonic', 'major', 'major'], room: 'room',
      band: { lead: ['musicbox', 'toypiano', 'glock', 'xylo'], counter: ['clarinet', 'bassoon', 'recorder'], comp: ['pizz', 'uke'], arp: ['celesta', 'marimba'],
        pad: ['clarinet', 'warm'], bass: ['pizz', 'bassoon', 'tuba'] }, vol: { pad: 0.5, bass: 1.15, comp: 0.95, arp: 0.85 }, join: { arp: 0, bass: 0.3 },
        n: { pad: 3, comp: 3, arp: 3 }, kit: { kick: 'kick_soft', snare: 'snare_brush' },
      maj: { a: ['I V I V I V V7 I', 'I IV I V7 I IV V7 I', 'I vi ii V7 I vi V7 I'],
        b: ['IV I V7 I IV I II7 V7', 'vi iii IV I vi II7 V7 V7', 'III7 vi II7 V7 I VI7 II7 V7'] },
      min: { a: ['i V7 i V7 i V7 V7 i', 'i iv V7 i i iv V7 i'], b: ['VI III iv i VI III V7 V7'] },
      drums: { lo: { triangle_mute: 'x...x...x...x...', block_hi: '..o...o...o...o.' },
        on: [{ block_hi: 'x...x...x...x...', block_lo: '..x...x...x...x.', kick: 'x.......x.......', snare: '....x.......x...' },
        { block_hi: 'x..xx...x..xx...', kick: 'x...x...x...x...', snare: '..x...x...x...x.', triangle: 'x...............' }],
        up: { tamb: '....x.......x...', castanet: '......xx......xx' },
        fill: [{ kick: 'x.......x.......', block_hi: 'x.x.x.x.........', block_lo: '........x.x.xxxx' }, { snare: 'x.xxx.xxx.xxx...', kick: 'x...x...x...x...' }] },
      bass: ['1 . 5, . 1 . 5, .', '1 . 3 . 5 . > .'], comp: ['..x...x...x...x.', '..x...x...x...x.'], arp: ['0.2.1.2.0.2.1.2.', '0.1.2.1.0.1.2.1.'], pad: 'hold',
        gate: { bass: 0.6, comp: 0.5 },
      hook: ['7.5.4.2.4---2---|5.4.2.1.2-------', '2.4.2.4.7---4---|1.2.1.2.5---2---', '4-42..2-0---4---|5-52..2-1-------', '0.2.4.7.5.4.2---|1.3.5.4.2-------'],
        reply: ['4.2.1.2.0---....|1.a.0.1.a-------', '2.2.1.1.0---2---|1-------........'],
        high: ['7-------5.7.8---|7---5---4-------', '9.8.7.5.7---4---|8.7.5.4.5-------'], tune: { harmony: 'thirds', color: 2, gate: 0.7, grace: 0.1 }
    },
    pirate: {
      gain: 1, bpm: [96, 112], beats: 2, div: 6, scale: ['harmonic', 'dorian', 'dorian', 'major'], room: 'hall',
      band: { lead: ['accordion', 'fiddle', 'tinwhistle'], counter: ['choir', 'horn', 'fiddle'], comp: ['accordion', 'steel'], pad: ['choir', 'strings'],
        arp: ['mandolin', 'pizz'], bass: ['tuba', 'cello'], timp: ['timp'] }, vol: { comp: 0.7, pad: 0.85, bass: 1.05, arp: 0.8 }, join: { arp: 0.05, bass: 0.25 },
        n: { comp: 3, arp: 3 },
      maj: { a: ['I I IV V I IV V I', 'I V I IV I V V I'], b: ['vi vi iii iii IV I V V', 'IV I V I IV I II7 V'] },
      min: { a: ['i i VII VII i i V7 i', 'i VII i V7 VI VII V7 i', 'i iv i V7 i iv V7 i'],
        b: ['III VII i V7 III VII iv V7', 'VI VI III III iv iv V7 V7', 'VI VII i i VI VII V7 V7'] },
      drums: { lo: { tamb: 'x.....o.....', stomp: 'o.....o.....' }, on: [{ stomp: 'x.....x.....', snare_march: '....o.x...oo', tamb: '..4.x...4.x.' },
        { stomp: 'x...x.x...x.', snare_march: 'x.oox.x.oox.', clap: '......x.....', crash: 'o...........|............|............|............' }],
        up: { tom_lo: 'x.....x...x.', tamb: 'x.4.4.x.4.4.', stomp: '......x.....' },
        fill: [{ stomp: 'x.....x.....', snare_march: 'x.xxx.xxxxxx' }, { stomp: 'x..x..x.x.x.', tom: 'x..x..x.x.x.', snare_march: '......xxxxxx' }] },
      bass: ['1 . . 5, . .', '1 . 1 5, . >'], comp: ['....x.....x.', 'x---x.x---x.'], arp: ['0.1.2.0.1.2.', '0.2.1.3.2.1.'], pad: 'hold',
        timp: ['1 . . 5, . .', '1 . 1 5, 5, 5,'], gate: { bass: 0.7, comp: 0.6, arp: 0.5 },
      hook: ['0---2-4---2-|5-4-2-4-----', '7---5-4---2-|1-2-4-1-----', 'c---0-0-1-2-|1---a-c-----', '4-4-5-4---2-|0-1-2-1-----'],
        reply: ['2---1-0---a-|0-a-c-0-----', '4-5-4-2-1-2-|1---a-0-----'],
        high: ['7---8-9---7-|8---5-7-----', '9---7-8---5-|7-5-4-5-----', '7-7-7-5---4-|5-4-2-4-----'],
        tune: { grace: 0.22, harmony: 'thirds', color: 2, gate: 0.9, pickup: 0.7 }
    },
    space: {
      gain: 0.97, bpm: [88, 106], scale: ['minor', 'dorian', 'lydian', 'lydian'], room: 'cave', echo: [0.75, 0.36],
      band: { lead: ['theremin', 'square', 'halo', 'saw'], counter: ['fm', 'halo'], pad: ['halo', 'supersaw', 'choir'], arp: ['fm', 'pulse', 'celesta'],
        bass: ['synthbass', 'sub'], comp: ['fm'] }, kit: { kick: 'kick_808', snare: 'clap' }, vol: { pad: 1.1, arp: 0.8, bass: 0.95, comp: 0.6, lead: 0.95 },
        join: { arp: 0.05 },
      maj: { a: ['I I II II I I II II', 'I II vi II I II vi V', 'I V/7 II II I V/7 IV V'], b: ['vi II I V vi II V V', 'bVI bIII bVII IV bVI bIII V V'] },
      min: { a: ['i i VI VI i i VI VII', 'i IV i IV i IV VII VII', 'i VII IV IV i VII IV V'], b: ['VI III VII i VI III VII VII', 'iv i VI VII iv i V V'] },
      drums: { lo: { hat: '....4.......4...' }, on: [{ kick: 'x.......x.x.....', snare: '....x.......x...', hat: '4.x.4.x.4.x.4.x.' },
        { kick: 'x..x....x.x.....', snare: '....x.......x...', hat: 'x.44x.44x.44x.4o', shaker: '..x...x...x...x.' }],
        up: { hat: '.3.3.3.3.3.3.3.3', block_hi: '...o..o....o....', tamb: '....x.......x...' },
        fill: [{ kick: 'x.......x.......', snare: '....x...x...x.xx', tom_lo: '......x...x.....' }] },
      bass: ['1 . . 1 . . 1 . 1 . . 1 . . 8 .', '1 - - . 1 . 8 - - . 1 . 5 - 7 -'], comp: ['x-----..........', 'x--x--x-........'],
        arp: ['0.2.1.3.2.4.3.1.', '0123432101234321'], pad: 'hold', gate: { bass: 0.8, arp: 0.6 },
      hook: ['0-------4-------|6-----5-4-------', '0---4---3-------|2---4---3-2-0---', '4-------3---2---|4---------------', '7---4---8-------|7---5---4-------'],
        reply: ['2-------1---0---|1-----2-........', '4---3---2---1---|2---------......'],
        high: ['7-------9-------|8---7---6-------', '9-------8---7---|8-----5-7-------'], tune: { slide: 0.5, color: 1.2, harmony: 'none', long: 1 }
    },
    circus: {
      gain: 1.22, bpm: [132, 150], scale: ['harmonic', 'major', 'major'], room: 'open',
      band: { lead: ['calliope', 'trumpet', 'clarinet', 'xylo'], counter: ['bone', 'flute', 'clarinet'], comp: ['brass', 'accordion'], bass: ['tuba'],
        pad: ['clarinet'], arp: ['calliope', 'glock'] }, vol: { comp: 0.75, bass: 1.0, pad: 0.45, arp: 0.6 }, join: { arp: 0, bass: 0.25, comp: 0.35 },
        n: { comp: 3, pad: 3, arp: 3 },
      maj: { a: ['I I V7 V7 V7 V7 I I', 'I #io7 ii V7 I #io7 V7 I', 'I III7 VI7 VI7 II7 II7 V7 V7'],
        b: ['III7 III7 VI7 VI7 II7 II7 V7 V7', 'IV IV I I II7 II7 V7 V7', 'vi III7 vi III7 IV I II7 V7'] },
      min: { a: ['i i V7 V7 V7 V7 i i', 'i II7 V7 i i II7 V7 i'], b: ['iv i V7 i iv i II7 V7'] },
      drums: { lo: { snare_march: 'o.o.o.oo', triangle: 'x...............' },
        on: [{ kick: 'x...x...x...x...', snare: '..x...x...x...x.', crash: 'o...............|................' },
        { kick: 'x...x...x...x...', snare: '..x...x...x.x.x.', crash: '4.......4.......' }],
        up: { cowbell: '......x.......x.', tamb: '..x...x...x...x.', block_hi: 'x.x.....x.x.....' },
        fill: [{ kick: 'x...x...x...x...', snare_march: 'xxxxxxxxxxxxxxxx', crash: '............x...' },
        { kick: 'x...x...x.......', snare: '..x...x.x.xxx...', cowbell: '............x.x.' }] },
      bass: ['1 . 5, . 1 . 5, .', '1 . 5, . 1 . 7, >'], comp: ['..x...x...x...x.', '..x...x...x...x.'], arp: ['0.2.1.2.0.2.1.2.', '0.1.2.3.2.1.2.1.'], pad: 'hold',
        gate: { bass: 0.6, comp: 0.4, arp: 0.5 },
      hook: ['7-7-5-4-5-5-4-2-|4-4-2-1-2-------', '0-2-4-2-4-7-4-2-|5-4-3-4-2-------', '4-3-4-5-4---2---|1-0-1-2-1-------', '7---4-5-4---2---|0-2-4-2-1-------'],
        reply: ['2-1-2-4-2---0---|1-0-a-0-1-------', '5-4-2-4-1-2-1-a-|0-------........'],
        high: ['7-------8-7-5---|4---5---7-------', '9-8-7-8-9---7---|8-7-5-7-8-------'], tune: { chroma: 0.5, harmony: 'thirds', color: 1.8, gate: 0.7, grace: 0.15 }
    },
    carnival: {
      gain: 1.26, bpm: [112, 128], scale: ['minor', 'major', 'major'], room: 'open',
      band: { lead: ['steeldrum'], counter: ['brass', 'flute'], comp: ['steeldrum', 'uke'], arp: ['marimba', 'steeldrum'], pad: ['ooh'],
        bass: ['finger', 'synthbass'] }, vol: { comp: 0.75, arp: 0.8, pad: 0.55, bass: 1.05, lead: 1.1 }, join: { arp: 0.05 }, n: { comp: 3, arp: 3 },
      maj: { a: ['I I IV V I I IV V', 'I IV I V I IV V I', 'I vi IV V I vi IV V'], b: ['IV V I vi IV V I I', 'IV I V I IV I II7 V'] },
      min: { a: ['i VII VI VII i VII VI V', 'i iv V i i iv V i'], b: ['VI VII i i VI VII V V'] },
      drums: { lo: { shaker: 'x.4xx.4xx.4xx.4x', conga_mute: 'x..o..o.x..o..o.' },
        on: [{ kick: 'x...x...x...x...', snare_tight: '...x..x....x..x.', shaker: 'x.4xx.4xx.4xx.4x' },
        { kick: 'x...x...x...x...', snare_tight: '...x..x....x..xx', cowbell: 'x.xxx.x.x.xxx.x.', hat: '..o...o...o...o.' }],
        up: { conga_hi: '..x..xx...x..xxx', agogo_hi: 'x..x...x....x...', agogo_lo: '......x...x...x.', tamb: 'x.x.x.x.x.x.x.x.' },
        fill: [{ kick: 'x...x...x...x...', snare_tight: '...x..x.x.xxx.xx', tom: '........x.......' },
        { kick: 'x...x...x...x...', conga_hi: 'xx.xx.xx........', conga_lo: '........xx.xxxxx' }] },
      bass: ['1 . . 1 . . 5 . 8 . . 8 . . 5 .', '1 . . 5 . . 8 . 1 . . 5 . > . .'], comp: ['..x...x...x...x.', '...x..x....x..x.'],
        arp: ['0.12.1.20.12.1.2', '0..1..2.3..2..1.'], pad: 'hold', gate: { bass: 0.7, comp: 0.6 },
      hook: ['4-4-5-4-2--4--0-|2-2-4-2-1-------', '0-2-4--4--5-4---|2-4-5--5--7-5---', '7--7--5-4--5--4-|2--2--1-0-------', '4--5--7-..5-4-2-|4--2--1-2-------'],
        reply: ['2-2-1-0-..1-2---|1--a--1-........', '5--4--2-1--2--1-|0-------........'],
        high: ['7---8---9--8--7-|8--7--5-7-------', '9--9--8-7--8--7-|5--7--8-7-------'], tune: { harmony: 'thirds', color: 1.4, tremolo: 0.35, gate: 0.9 }
    },
    medieval: {
      gain: 1.07, bpm: [98, 118], scale: ['dorian', 'dorian', 'mixolydian'], room: 'church',
      band: { lead: ['recorder', 'shawm', 'lute', 'hurdy'], counter: ['shawm', 'violin', 'recorder'], comp: ['lute'], arp: ['lute', 'harp'], pad: ['hurdy', 'strings'],
        bass: ['cello'] }, vol: { pad: 0.75, comp: 1.0, arp: 0.95 }, join: { arp: 0, bass: 0.25 }, n: { pad: 3, arp: 3, comp: 3 }, kit: { kick: 'bodhran' },
      maj: { a: ['I bVII I I I bVII V I', 'I I bVII IV I I V I'], b: ['IV I bVII I IV I V I', 'vi V IV I vi V V I'] },
      min: { a: ['i5 i5 VII VII i5 i5 v i5', 'i VII i v i VII v i', 'i VII III IV i VII v i'], b: ['III VII i VII III VII v i', 'IV i VII i IV i v i'] },
      drums: { lo: { tamb: 'x...4.4.x...4.4.' }, on: [{ kick: 'x.....x.x.....x.', bodhran_tap: '..o.x.....o.x.oo', tamb: '....x.......x...' },
        { kick: 'x...x.x.x...x.x.', bodhran_tap: '..x...o...x...oo', tamb: 'x.x.x.xxx.x.x.xx' }],
        up: { zill: 'x...............|........x.......', sleigh: '....x.......x...' },
        fill: [{ kick: 'x...x...x.x.x...', bodhran_tap: '..x...x.....xxxx', tamb: 'x.x.x.x.xxxxxxxx' }] },
      bass: ['1 - - - - - - -', '1 - - - 5, - - -'], comp: ['x---..x-x---....', 'x...x.x.x...x.x.'], arp: ['0.1.2.1.0.1.2.1.', '0.2.1.2.0.2.1.2.'], pad: 'hold',
      hook: ['0---4---4-5-4-2-|3-2-1-0-1-------', '4-3-2-1-2---0---|1-2-3-1-0-------', '0-0-1-2-3-2-1-0-|a---0---0-------', '4---4-5-7---5-4-|5-4-3-2-3-------'],
        reply: ['2-1-0-1-2---1---|0---a---0-------', '3-2-3-4-2-1-0---|a---c---0-------'],
        high: ['7---5-4-5---4---|3-4-5---4-------', '7-6-5-6-7---4---|5-4-3-2-4-------'], tune: { harmony: 'fourths', grace: 0.3, color: 2 }
    },
    bossa: {
      gain: 1.05, bpm: [122, 138], scale: ['dorian', 'major', 'major'], room: 'room',
      band: { lead: ['flute', 'whistle', 'clarinet', 'vibes'], counter: ['strings', 'vibes'], comp: ['nylon'], pad: ['strings', 'warm'], bass: ['upright', 'finger'],
        arp: ['vibes'] }, vol: { pad: 0.7, comp: 1.25, bass: 1.0, arp: 0.7, lead: 0.95 }, join: { comp: 0.05, bass: 0.25, arp: 0.6 }, kit: { kick: 'kick_soft' },
      maj: { a: ['Imaj7 Imaj7 II7 II7 ii7 V7 Imaj7 bII7', 'Imaj9 VI7 ii9 V13 Imaj9 VI7 ii9 V7b9', 'Imaj7 Imaj7 vi7 vi7 ii7 V7 iii7_VI7 ii7_V7'],
        b: ['IVmaj7 iv6 iii7 VI7 II7 II7 ii7 V7', 'iii7 VI7 ii7 V7 iv7 bVII7 iii7_VI7 ii7_V7'] },
      min: { a: ['i7 i7 ii7b5 V7 i7 iv7 VII7 IIImaj7', 'i6 i6 iv6 iv6 ii7b5 V7 i6 V7'], b: ['iv7 VII7 IIImaj7 VImaj7 ii7b5 V7 i7 V7', 'VImaj7 VImaj7 i7 i7 II7 II7 ii7b5 V7'] },
      drums: { lo: { shaker: 'x.4.x.4.x.4.x.4.' }, on: [{ kick: 'x.....x.x.....x.', rim: 'x.....x.....x...|....x.....x.....', shaker: 'x.4.x.4.x.4.x.4.' },
        { kick: 'x.....x.x.....x.', rim: 'x.....x.....x...|....x.....x.....', ride: 'x.4.x.4.x.4.x.4.' }],
        up: { triangle_mute: '....x.......x...', tamb: '..4...4...4...4.', hat_foot: '....x.......x...' },
        fill: [{ kick: 'x.....x.x.....x.', rim: 'x.....x...x.x.x.', snare_brush: '............x.x.' }] },
      bass: ['1 - - 5, 5, - - 1', '1 - - 5 5 - - >1'], comp: ['x---..x-..x---..|..x---..x-..x---', 'x-..x---..x-..x-|..x---..x---....'],
        arp: ['....0.1.2.....1.', '0.....2.1...3...'], pad: 'hold',
      hook: ['4-----5-4---2---|1-----2-1---a---', '2---4-----5-4---|2---1-----2-----', '7-----5-4-----2-|4-----2-1-------', '..0-1-2-4-------|..4-2-1-2-------'],
        reply: ['..2-1-0-1-----0-|a-----0-........', '4-----2-1---2---|0-------........'],
        high: ['7-------8---7---|5-----4-5-------', '4---5---7-----9-|8---7---5-------'], tune: { color: 0.4, harmony: 'none', grace: 0.08 }
    },
    gospel: {
      gain: 1.03, bpm: [94, 112], beats: 4, div: 3, scale: ['minor', 'major', 'major'], use: [1, 2, 3, 5, 6], min_use: [1, 3, 4, 5, 7], room: 'hall',
      band: { lead: ['organ', 'choir', 'piano'], counter: ['choir', 'brass'], comp: ['piano'], pad: ['organ', 'choir'], bass: ['finger', 'upright'], arp: ['piano'] },
        vol: { pad: 0.85, comp: 1.2, bass: 1.05, arp: 0.7 }, join: { comp: 0.25, bass: 0.35, arp: 0 },
      maj: { a: ['I I7 IV #ivo7 I/5 VI7 II7_V7 I', 'I IV I I7 IV I V7 I', 'I V/7 vi I/5 IV I/3 ii7 V7'],
        b: ['IV #ivo7 I VI7 II7 II7 V7 V7', 'vi III7 vi II7 IV I V7 V7'] },
      min: { a: ['i i iv iv i V7 i V7', 'i VII VI V7 i iv V7 i'], b: ['VI VII i i iv iv V7 V7'] },
      drums: { lo: { tamb: '4.44.44.44.4', clap: '...o.....o..' }, on: [{ kick: 'x.....x.....', clap: '...x.....x..', hat: 'x.xx.xx.xx.x', tamb: '...x.....x..' },
        { kick: 'x..x.xx..x.x', clap: '...x.....x..', snare: '...x.....x..', tamb: 'x.xx.xx.xx.x' }],
        up: { stomp: 'x..x..x..x..', tamb: 'x4xx4xx4xx4x', ride: 'x.xx.xx.xx.x' },
        fill: [{ kick: 'x.....x.....', snare: '...x..xxxxxx', clap: '...x.....x..' }, { kick: 'x..x..x..x..', snare: 'x.xx.xx.xxxx' }] },
      bass: ['1 . 1 3 . 3 5 . 6 8 . >', '1 . . 1 . 5 6 . . 5 . >'], comp: ['x.xx..x.xx..', 'x..x.xx..x.x'], arp: ['0..1.2..1...', '0.12.1..2.1.'], pad: 'hold',
        gate: { bass: 0.8, comp: 0.7 },
      hook: ['2-.3-.5--3-.|2-.0-.1-----', '3--5-.5-6-.5|3-.2-.3-----', '0-.0-12--3-.|5--3-.2-----', '5--5-.6-.5--|3--2-.3-----'],
        reply: ['3-.2-.0--1-.|0-----......', '2-.1-.0--a-.|0-----......'], high: ['5-----7--6-.|5--6-.5-----', '7--7-.8--7-.|6--5-.6-----'],
        tune: { harmony: 'thirds', color: 1.0, grace: 0.25, slide: 0.1 }
    }
  };
  PK.STYLES = Object.keys(STYLES);

  /* =================================================================== 5
     THE COMPOSER.  PK.compose({style, key, scale, bpm, seed, mood, energy,
     length}) gives back a song in exactly the form a person would write (see
     the top of the file), so it can be printed, changed, or played as it is.

     A tune starts from two bars somebody wrote.  They are set down where
     they sit best on the first chords, then answered, repeated, and brought
     home; and every note is then allowed to move a little, all of them at
     once (tune()), so that the strong ones land on the chord, the weak ones
     walk between them, a leap is followed by a step back, and the shape that
     was written still shows. */

  /* where each instrument likes to sing: the middle of its good notes */
  var HOME = {
    flute: 76, violin: 74, fiddle: 74, cello: 60, whistle: 80, trumpet: 71, clarinet: 70, horn: 64, bone: 60, brass: 67, mutet: 71, recorder: 80, tinwhistle: 84,
      shaku: 72, ney: 69, panpipe: 76, shawm: 71, bassoon: 52,
    harmonica: 74, accordion: 73, melodica: 72, calliope: 77, organ: 71, pipes: 67, epiano: 74, piano: 75, honky: 74, toypiano: 81, harpsichord: 74, clav: 65,
      musicbox: 84, celesta: 84, glock: 88, vibes: 74, marimba: 72,
    xylo: 84, kalimba: 76, steeldrum: 72, nylon: 68, steel: 66, twang: 66, mute: 62, banjo: 69, mandolin: 76, uke: 72, harp: 74, koto: 72, oud: 65, lute: 68, sitar: 64,
      pizz: 68, strings: 74, choir: 69, ooh: 71, hurdy: 69,
    square: 74, pulse: 75, chip: 76, chipsq: 74, saw: 71, supersaw: 72, theremin: 74, fm: 74, halo: 76, erhu: 72, tuba: 45, bell: 72, pluck: 70
  };
  /* the last bar of a tune, by how many steps there are in it */
  var LANDINGS = {
    16: ['0-------........', '1---0---........', '0---0-0-0---....', '2-1-0-------....', '0-0-..0---......'],
    12: ['0-------....', '1---0-----..', '0---0-0-----', '2-1-0-----..']
  };
  /* what a second player drops into the tune's silences */
  var ASIDES = {
    16: ['....0-1-2---....', '......2-1-0-----', '....4-2-4-2-0---', '......0-2-4-----', '....0---2-1-0---'],
    12: ['....0-1-2-..', '......2-1-0-', '..4-2-1-0-..', '......0-2-4-']
  };
  /* bands of machines, who do play on the grid */
  var TIGHT = { chip: 1, synthwave: 1, disco: 1, space: 1, jungle: 1 };
  var SMASH = { orchestral: 1, disco: 1, funk: 1, synthwave: 1, carnival: 1, latin: 1, jungle: 1, samba: 1, space: 1, folk: 0 };

  function readCell(text, at) {
    var t = trimBar(text), out = [], on = null;
    for (var i = 0; i < t.length; i++) {
      var c = t[i];
      if (c === '-') { if (on) on.l++; } else if (c === '.') on = null;
      else out.push(on = { s: at + i, l: 1, c: c >= '0' && c <= '9' ? +c : 96 - c.charCodeAt(0) });
    }
    return out;
  }
  /* how much a place in the bar matters, 0..1 */
  function weigh(step, beats, div) {
    var p = PK.mod(step, beats * div);
    if (p === 0) return 1;
    if (beats % 2 === 0 && p === beats * div / 2) return 0.85;
    if (p % div === 0) return 0.65;
    return div % 2 === 0 && p % (div / 2) === 0 ? 0.3 : 0.14;
  }
  /* how badly a note rubs against a chord, 0 (belongs) to 4 */
  function rub(m, c, color) {
    var d = PK.mod(m - c.r, 12), i;
    for (i = 0; i < c.iv.length; i++) if (PK.mod(c.iv[i], 12) === d) return i === 1 ? 0 :
      (i === 0 ? 0.08 : (c.iv[i] === 10 || c.iv[i] === 11 ? 0.12 + 0.12 * color : 0.05));
    // a bare fifth minds less: it leaves the third to the tune
    if (c.iv.length === 2) return d === 3 || d === 4 ? 0.2 : (d === 2 || d === 9 || d === 10 ? 1.1 : 2.6);
    for (i = 0; i < c.iv.length; i++) if (PK.mod(d - c.iv[i], 12) === 1) return 4;                        // right on top of a chord note
    return 0.5 + color;
  }

  /* The whole tune at once.  notes: [{s, l, at (where on the ladder it was
     written), c, end}]; ladder: every pitch it may use, low to high.  The
     cheapest path wins. */
  function tune(notes, ladder, chords, o, R) {
    var N = notes.length, K = ladder.length, best = [], from = [], i, k, j, w;
    if (!N) return [];
    notes.forEach(function (n) {
      // a note held over a stronger place belongs to that place, and to its chord
      n.w = weigh(n.s, o.beats, o.div); n.ch = chords[chordAt(chords, n.s)].c;
      for (var q = Math.ceil(n.s + 0.01); q < n.s + n.l - 0.01; q++) {
        w = weigh(q, o.beats, o.div) * 0.92;
        if (w > n.w + 0.2) { n.w = w; n.ch = chords[chordAt(chords, q)].c; }
      }
      if (n.l >= o.div) n.w = Math.max(n.w, 0.6);
    });
    function pitch(n, i) {                                       // the ladder's note, bent the way the chord wants it
      var m = ladder[i], d = PK.mod(m - n.ch.r, 12), iv = n.ch.iv;
      if (n.ch.deg.indexOf(d) >= 0) return m;
      for (var x = 0; x < iv.length; x++) { var t = PK.mod(iv[x], 12); if (t === d + 1) return m + 1; if (t === d - 1) return m - 1; }
      return m;
    }
    for (i = 0; i < N; i++) {
      var n = notes[i], p = notes[i - 1], row = [], back = [];
      for (k = 0; k < K; k++) {
        var m = pitch(n, k), r = rub(m, n.ch, o.color), off = k - n.at, here = r * (n.w > 0.5 ? 1.9 * n.w : (n.l > 2 ? 0.9 : 0.28)) + 0.55 * off * off * (n.firm || 1) +
          R() * 0.25;
        if (m < o.lo) here += (o.lo - m) * 1.2; else if (m > o.hi) here += (m - o.hi) * 1.2;
        if (n.end) { var e = PK.mod(m - n.end.r, 12), y = n.end.want.indexOf(e); here += y < 0 ? 7 : y * 0.8; }
        if (i === N - 1 && o.to !== undefined) here += Math.max(0, Math.abs(m - o.to) - 9) * 1.5;      // the first tune comes after this one
        var low = 1e9, who = 0;
        if (!i) low = o.from === undefined ? 0 : Math.max(0, Math.abs(m - o.from) - 9) * 1.5;
        else for (j = 0; j < K; j++) {
          var pm = pitch(p, j), d = Math.abs(m - pm), was = n.c - p.c, st = k - j, c = best[i - 1][j];
          if (d > 12) c += 60; else if (d === 6) c += 1.6; else if (d > 9 && d < 12) c += 2.6;
          c += 0.35 * Math.min(6, Math.abs(st - was));             // keep the written step
          if (st === 0 && was !== 0) c += 0.9;
          if (Math.abs(st) > 2 && Math.abs(was) < Math.abs(st)) c += 0.5 * (Math.abs(st) - 2);
          if (rub(pm, p.ch, o.color) > 1 && Math.abs(st) !== 1) c += 1.6;       // a passing note has to pass
          if (c < low) { low = c; who = j; }
        }
        row.push(low + here); back.push(who);
      }
      best.push(row); from.push(back);
    }
    k = 0;
    for (j = 1; j < K; j++) if (best[N - 1][j] < best[N - 1][k]) k = j;
    for (i = N - 1; i >= 0; i--) { notes[i].k = k; notes[i].m = pitch(notes[i], k); k = from[i][k]; }
    return notes;
  }

  PK.compose = function (spec) {
    if (typeof spec === 'string') spec = { style: spec };
    spec = spec && typeof spec === 'object' ? spec : {};
    var name = own(STYLES, spec.style) ? spec.style : 'toybox', st = STYLES[name], root = PK.rng(PK.hash(name + ':' + (spec.seed === undefined ? 1 : spec.seed)));
    // a stream each, so that changing the drums never changes the tune
    var rBand = root.fork('band'), rHarm = root.fork('harmony'), rTune = root.fork('tune'), rBeat = root.fork('beat'), rFeel = root.fork('feel');
    var energy = within(spec.energy, 0.5, 0, 1), mood = spec.mood === undefined ? rBand() * 2 - 1 : within(spec.mood, 0, -1, 1), asked = readKey(spec.key);
    var scaleName = spec.scale ? readScale(spec.scale, asked[1]).name :
      (asked[1] ? 'minor' : st.scale[Math.min(st.scale.length - 1, Math.floor((mood + 1) / 2 * st.scale.length))]);
    var scale = readScale(scaleName), minor = scale.notes[2] === 3, key = spec.key === undefined ? rBand.pick([0, 2, 3, 5, 7, 9, 10]) : asked[0];
    var beats = st.beats || 4, div = st.div || 4, perBar = beats * div,
      bpm = Math.round(within(spec.bpm, st.bpm[0] + (st.bpm[1] - st.bpm[0]) * PK.clamp01(energy * 0.84 + rBand() * 0.16), 40, 240));
    var T = st.tune || {}, words = minor ? st.min : st.maj, tonic = 60 + key - (key > 6 ? 12 : 0);
    var use = scale.use.length < 7 ? scale.use : (words.use || (minor && st.min_use) || st.use || scale.use), stepSec = 60 / bpm / div;

    // -------------------------------------------------- who turned up
    var band = {}, roles = ['lead', 'counter', 'comp', 'pad', 'arp', 'bass', 'timp'];
    roles.forEach(function (r) {
      var from = st.band[r];
      if (!from) return;
      // nobody plays two parts, if there is anybody else
      var free = from.filter(function (x) { return !band.lead || x !== band.lead.i; }),
        b = band[r] = { i: rBand.pick(free.length ? free : from), vol: +(st.vol && st.vol[r] || 1).toFixed(3) };
      ['join', 'gate', 'send', 'n'].forEach(function (k) { if (st[k] && st[k][r] !== undefined) b[k] = st[k][r]; });
    });
    var second = st.band.lead.filter(function (x) { return x !== band.lead.i; }), other = second.length && rBand.chance(0.55) ? rBand.pick(second) : null;

    // ------------------------------------------------------- the chords
    function eight(t) { var l = t.trim().split(/\s+/); while (l.length < 8) l = l.concat(l); return l.slice(0, 8).map(function (c) { return c.replace(/_/g, ' '); }); }
    var A = eight(rHarm.pick(words.a)), B = eight(rHarm.pick(words.b)), trio = st.trio && !minor ? st.trio : 0;

    // ------------------------------------------------------- the tunes
    function rungs(middle, below, above) {
      var out = [];
      for (var m = middle - below; m <= middle + above; m++) { var j = scale.notes.indexOf(PK.mod(m - key, 12)); if (j >= 0 && use.indexOf(j + 1) >= 0) out.push(m); }
      return out;
    }
    /* eight bars from four two-bar cells; ``like`` says which earlier one a
       cell should sit where that one sat */
    function melody(bars, cells, shift, middle, R, from, to) {
      var chords = readChords(bars, perBar, 8, PK.mod(key + shift, 12), scale),
        o = { beats: beats, div: div, color: T.color === undefined ? 1 : T.color, lo: middle - 9, hi: middle + 10, from: from, to: to };
      var ladder = rungs(middle - shift, 13, 14).map(function (m) { return m + shift; }), mid = 0, all = [], seats = [], i;
      for (i = 0; i < ladder.length; i++) if (Math.abs(ladder[i] - middle) < Math.abs(ladder[mid] - middle)) mid = i;
      var home = PK.mod(key + shift, 12), last = chords[chords.length - 1].c, done = last.r === home;
      cells.forEach(function (cell, u) {
        var notes = readCell(cell.t, u * 2 * perBar), seat = 0, cost = 1e9, sum = 0;
        if (u === 3) {
          // the way home: the last bar is a landing, on the tonic if the harmony gets there
          notes = notes.filter(function (n) { return n.s < 7 * perBar; });
          notes.forEach(function (n) { n.l = Math.min(n.l, 7 * perBar - n.s); });
        }
        notes.forEach(function (n) { sum += n.c; });
        for (var a = 0; a < ladder.length; a++) {
          var e = Math.abs(a + sum / Math.max(1, notes.length) - mid - (cell.up || 0)) * 0.42 + R() * 0.5;
          if (cell.like !== undefined) e += Math.abs(a - seats[cell.like] - (cell.move || 0)) * 0.9;
          if (u === 0 && from !== undefined) e += Math.max(0, Math.abs(ladder[PK.clamp(a + notes[0].c, 0, ladder.length - 1)] - from) - 9) * 1.6;
          notes.forEach(function (n) {
            var k = a + n.c, w = weigh(n.s, beats, div);
            if (k < 0 || k >= ladder.length) { e += 6; return; }
            e += rub(ladder[k], chords[chordAt(chords, n.s)].c, o.color) * w * (n.l > 1 ? 1 : 0.6) * (4 / Math.max(4, notes.length));
          });
          if (e < cost) { cost = e; seat = a; }
        }
        seats.push(seat);
        notes.forEach(function (n) { n.at = PK.clamp(seat + n.c, 0, ladder.length - 1); n.firm = u === 0 || cell.like !== undefined ? 1.15 : 0.85; });
        if (u === 0 && to === undefined) o.to = to = ladder[notes[0].at];                 // it will be sung again: end within reach of the start
        if (u === 3) {
          var near = notes.length ? notes[notes.length - 1].at : mid, foot = near, reach = 99;
          for (i = 0; i < ladder.length; i++) {
            var good = done ? PK.mod(ladder[i] - home, 12) === 0 : rub(ladder[i], last, 0) < 0.2;
            if (good && Math.abs(i - near + 0.5) < reach && Math.abs(ladder[i] - middle) < 11 && (to === undefined || Math.abs(ladder[i] - to) < 12)) {
              reach = Math.abs(i - near + 0.5); foot = i; }
          }
          var land = readCell(R.pick(LANDINGS[perBar] || LANDINGS[16]), 7 * perBar);
          land.forEach(function (n, x) {
            n.at = PK.clamp(foot + n.c, 0, ladder.length - 1);
            if (x === land.length - 1) n.end = done ? { r: home, want: [0, minor ? 3 : 4, 7] } : {
              r: last.r, want: last.iv.slice(0, 3).map(function (v) { return PK.mod(v, 12); }) };
          });
          notes = notes.concat(land);
        }
        all = all.concat(notes);
      });
      return tune(all, ladder, chords, o, R);
    }
    /* four cells that make a period: said, answered, said again, brought home */
    function period(lines, up, R) {
      var h = R.pick(lines.main), g = R.pick(lines.main), r1 = R.pick(lines.reply), r2 = R.pick(lines.reply), half = perBar;
      function mixed(x, y) { return trimBar(x).slice(0, half) + trimBar(y).slice(half); }
      var plan = R.weighted([['aaba', 3], ['abac', 4], ['seq', 2], ['abab', 2]]);
      if (R.chance(0.35)) h = mixed(h, g);                       // the front of one, the back of another
      if (plan === 'aaba') return [{ t: h, up: up }, { t: mixed(h, r1), like: 0 }, { t: r1, up: up + 1 }, { t: h, like: 0 }];
      if (plan === 'abab') return [{ t: h, up: up }, { t: r1, up: up }, { t: h, like: 0 }, { t: r1, like: 1 }];
      if (plan === 'seq') return [{ t: h, up: up }, { t: h, like: 0, move: R.chance(0.6) ? 1 : -1 }, { t: mixed(h, g), like: 0, move: 2 }, { t: r2, up: up }];
      return [{ t: h, up: up }, { t: r1, up: up }, { t: h, like: 0 }, { t: r2, up: up }];
    }
    var sing = HOME[band.lead.i] || 72;
    // a low tune needs room: the chords go under it, the broken ones over it
    if (sing < 68) [['pad', 47, 64], ['comp', 47, 64], ['arp', 67, 86]].forEach(function (r) { if (band[r[0]]) { band[r[0]].low = r[1]; band[r[0]].high = r[2]; } });
    var tuneA = melody(A, period({ main: st.hook, reply: st.reply }, 0, rTune), 0, sing, rTune);
    var tuneB = melody(B, period({ main: st.high, reply: rTune.chance(0.5) ? st.high : st.reply }, use.length < 7 ? 1 : 2, rTune), trio, sing + 2, rTune,
      tuneA[tuneA.length - 1].m, tuneA[0].m);

    /* a pitch, as a number a person could write: 5, 'b7', '#4' */
    function spell(m, shift) {
      var d = m - tonic - (shift || 0), o = Math.floor(d / 12), p = PK.mod(d, 12), j = scale.notes.indexOf(p);
      if (j >= 0) return j + 1 + 7 * o;
      j = scale.notes.indexOf(p + 1);
      if (j >= 0) return 'b' + (j + 1 + 7 * o);
      j = scale.notes.indexOf(p - 1);
      return j >= 0 ? '#' + (j + 1 + 7 * o) : 'b' + (8 + 7 * o);
    }
    /* how it is sung this time: louder on the strong places, with the
       ornaments that kind of band puts in.  again: 0 plain, 1.. freer */
    function sung(notes, shift, inst, again, R) {
      var out = [], gate = T.gate || 0.94, blink = 0.045 / stepSec, move = 12 * Math.round(((HOME[inst] || 72) - sing) / 12);
      notes.forEach(function (n, i) {
        var m = n.m + move, v = 0.66 + 0.2 * n.w + 0.05 * Math.min(2, Math.abs(n.c - (i ? notes[i - 1].c : 0)) / 3) + (R() - 0.5) * 0.05,
          l = n.l * (n.l > 1 ? gate : 1), next = notes[i + 1], prev = notes[i - 1], slide = 0;
        if (n.end) l = n.l;
        if (T.slide && prev && prev.s + prev.l >= n.s && n.m !== prev.m && Math.abs(n.m - prev.m) < 6 && n.l > 1 && R.chance(T.slide)) slide = '~';
        if (T.grace && !slide && n.l >= 3 && n.w > 0.5 && n.s > 0 && R.chance(T.grace * (0.6 + 0.5 * again))) out.push([+(n.s - blink).toFixed(3),
          spell(step(m, R.chance(0.7) ? 1 : -1), shift), +blink.toFixed(3), 0.5]);
        if (T.tremolo && n.l >= 4 && R.chance(T.tremolo)) {
          for (var x = 0; x < n.l; x++) out.push([n.s + x, spell(m, shift), 0.9, +(v * (x ? 0.62 + 0.2 * x / n.l : 1)).toFixed(2)]);
          return;
        }
        if (T.chroma && next && next.s === n.s + n.l && n.l === 2 && Math.abs(next.m - n.m) === 2 && R.chance(T.chroma * 0.6)) {
          out.push([n.s, spell(m, shift), 0.95, +v.toFixed(2)], [n.s + 1, spell(m + (next.m - n.m) / 2, shift), 0.95, +(v * 0.72).toFixed(2)]);
          return;
        }
        if (again && n.l >= 4 && n.l <= 8 && !n.end && next && R.chance(0.22)) {
          // the second time round a long note may walk to the next one
          var a = n.l / 2, w = step(m, next.m > n.m ? 1 : -1);
          out.push([n.s, spell(m, shift), +(a * gate).toFixed(3), +v.toFixed(2)], [n.s + a, spell(w, shift), +(a * gate).toFixed(3), +(v * 0.78).toFixed(2)]);
          return;
        }
        var e = [n.s, spell(m, shift), +l.toFixed(3), +Math.min(1, v).toFixed(2)];
        if (slide) e.push(slide);
        out.push(e);
      });
      function step(m, way) {
        for (var q = m + way; Math.abs(q - m) < 5; q += way) if (scale.notes.indexOf(PK.mod(q - key - (shift || 0), 12)) >= 0) return q;
        return m + way * 2;
      }
      return out;
    }
    /* a second voice under the tune, a third or a sixth away, on the chord */
    function under(notes, shift, inst) {
      var out = [], move = 12 * Math.round(((HOME[inst] || 69) - sing + 2) / 12), kind = T.harmony,
        want = kind === 'sixths' ? 9 : (kind === 'fourths' ? 5 : (kind === 'octave' ? 12 : 4)), was = null;
      notes.forEach(function (n) {
        if (n.l < 2) return;
        var pick = null, cost = 99;
        for (var d = 2; d <= 13; d++) {
          var m = n.m - d, e = Math.abs(d - want) * 0.5 + (n.w > 0.5 ? rub(m, n.ch, 0.6) : 0.5 * rub(m, n.ch, 0.4)) +
            (was !== null ? Math.max(0, Math.abs(m - was) - 4) * 0.3 : 0);
          if (scale.notes.indexOf(PK.mod(m - key - shift, 12)) < 0 && rub(m, n.ch, 0) > 0.2) e += 3;
          if (d === 6 || d === 11 || d === 10 || d === 2) e += 1.4;
          if (e < cost) { cost = e; pick = m; }
        }
        was = pick;
        out.push([n.s, spell(pick + move, shift), +(n.l * (T.gate || 0.94)).toFixed(3), +(0.55 + 0.15 * n.w).toFixed(2)]);
      });
      return out;
    }
    /* somebody answers from the back whenever the tune takes a breath */
    function aside(notes, bars, shift, inst, R) {
      var chords = readChords(bars, perBar, 8, PK.mod(key + shift, 12), scale), out = [], middle = (HOME[inst] || 70),
        ladder = rungs(middle - shift, 12, 12).map(function (m) { return m + shift; }), mid = Math.floor(ladder.length / 2);
      [3, 7].forEach(function (b) {
        var cell = readCell(R.pick(ASIDES[perBar] || ASIDES[16]), b * perBar), free = b * perBar;
        notes.forEach(function (n) { if (Math.floor(n.s / perBar) === b && n.l < perBar / 2) free = Math.max(free, n.s + n.l); });
        cell = cell.filter(function (n) { return n.s >= free; });
        cell.forEach(function (n) { n.at = PK.clamp(mid - 2 + n.c, 0, ladder.length - 1); });
        tune(cell, ladder, chords, { beats: beats, div: div, color: 0.6, lo: middle - 9, hi: middle + 9 },
          R).forEach(function (n) { out.push([n.s, spell(n.m, shift), +(n.l * 0.9).toFixed(3), 0.66]); });
      });
      return out;
    }

    // ------------------------------------------------------ the rhythm
    function tile(pattern, bars) { var p = trimBar(pattern), s = ''; while (s.length < bars * perBar) s += p; return s.slice(0, bars * perBar); }
    function kit(layer, bars, lo, hi, fill, late) {
      var out = { lo: lo, hi: hi }, all = {}, d;
      for (d in layer) if (typeof layer[d] === 'string') all[d] = 1;
      if (fill) for (d in fill) all[d] = 1;
      for (d in all) {
        var s = layer[d] ? tile(layer[d], bars) : tile('.', bars);
        if (fill) s = s.slice(0, (bars - 1) * perBar) + (fill[d] ? tile(fill[d], 1) : tile('.', 1));
        if (/[^.]/.test(s)) out[d] = s;
      }
      if (late || layer.late) out.late = late || layer.late;
      return out;
    }
    function beat(kind, bars, k) {
      var D = st.drums, on = D.on[(k + (energy > 0.8 ? 1 : 0)) % D.on.length], out = [], fill = rBeat.pick(D.fill), up = energy > 0.7 ? 0.74 : 0.84;
      if (kind === 'c' || kind === 'i') {
        out.push(kit(D.lo, bars, 0, 9));
        if (kind === 'c') out.push(kit(D.up, bars, 0.6, 9, fill)); else out.push(kit({}, bars, 0.42, 9, fill));
        if (kind === 'c') out[1].vol = 0.8;
        return out;
      }
      out.push(kit(D.lo, bars, 0, 0.42), kit(on, bars, 0.42, 9, fill), kit(D.up, bars, up, 9, { }));
      if (SMASH[name] && !on.crash) out.push({ lo: 0.55, hi: 9, crash: tile('x' + new Array(bars * perBar).join('.'), bars) });
      return out;
    }
    function low(bars, chordsText, which, R) {
      if (!st.bass) return null;
      var out = [], own = st.bass[Math.min(which, st.bass.length - 1)].split('|');
      for (var b = 0; b < bars; b++) {
        var two = /\s/.test(String(chordsText[b % chordsText.length]).trim()), next = String(chordsText[(b + 1) % chordsText.length]).split(' ')[0],
          same = next === String(chordsText[b % chordsText.length]);
        if (st.walk) out.push(two ? R.pick(['1 5 1 >', '1 3 1 >']) : R.pick(st.bass.filter(function (p) { return same === !/>/.test(p); })));
        else if (two && name !== 'latin') out.push(perBar === 12 ? '1 . . 5 . . 1 . . > . .' : '1 . . . 5 . . . 1 . . . 5 . > .');
        else if (two) out.push('- - . 5 - - >1 - - - . 5 - - >1 -');
        else out.push(own[b % own.length].trim());
      }
      out[0] = out[0].replace(/^- /, '1 ');                        // what is held over from the bar before needs a bar before
      return out.join(' | ');
    }

    // ------------------------------------------------------- the running order
    var barSec = beats * 60 / bpm, want = within(spec.length, 72, 16, 400), order = [], sections = {}, seen = {}, total = 0,
      run = barSec > 2.6 ? 'abacbab' : 'aabacbab';
    function make(kind, bars) {
      var k = seen[kind] = (seen[kind] || 0) + 1, id = { i: 'intro', a: 'verse', b: 'chorus', c: 'break' }[kind] + (k > 1 ? k : ''), hi = kind === 'b' ? 1 : 0,
        S = { bars: bars }, words8 = kind === 'b' ? B : A, shift = kind === 'b' ? trio : 0, notes = kind === 'b' ? tuneB : tuneA;
      S.chords = words8.slice(0, bars);
      if (shift) S.shift = shift;
      if (kind === 'i' && !minor && rHarm.chance(0.3)) S.chords = [A[0], A[1], A[A.length - 2], A[A.length - 1]].slice(0, bars);
      if (band.pad) S.pad = st.pad || 'hold';
      if (band.arp && st.arp) S.arp = st.arp[Math.min(hi, st.arp.length - 1)];
      if (band.comp && st.comp && kind !== 'i') S.comp = kind === 'c' ? { notes: st.comp[0], lo: 0.55, vol: 0.85 } : st.comp[Math.min(hi, st.comp.length - 1)];
      if (band.bass && kind !== 'i') S.bass = low(bars, S.chords, kind === 'c' ? 0 : hi, rBeat);
      if (kind === 'i' && band.bass) S.bass = { notes: low(bars, S.chords, 0, rBeat), lo: 0.5, vol: 0.9 };
      if (band.timp && st.timp && kind !== 'i') S.timp = st.timp[Math.min(hi, st.timp.length - 1)];
      S.drums = beat(kind, bars, hi);
      if (kind === 'a' || kind === 'b') {
        var inst = kind === 'b' && other ? other : band.lead.i;
        if (inst !== band.lead.i) S.use = { lead: inst };
        S.lead = sung(notes, shift, inst, k - 1, rFeel);
        if (band.counter) {
          var more = aside(notes, words8, shift, band.counter.i, rFeel);
          if (T.harmony && T.harmony !== 'none' && (kind === 'b' || k > 1)) more = under(notes, shift, band.counter.i).filter(function (n) {
            return !more.some(function (m) { return m[0] >= n[0] - 0.5 && m[0] < n[0] + n[2]; });
          }).concat(more);
          more.sort(function (x, y) { return x[0] - y[0]; });
          if (more.length) S.counter = more;
        }
        if (T.pickup && kind === 'a' && S.lead.length && notes[0].s === 0) lift(S.lead, notes, inst);
      } else if (kind === 'c' && band.counter) {
        // the tune again, from somebody else, while the drummer rests
        S.counter = { notes: sung(notes.filter(function (n) { return n.s < bars * perBar; }), shift, band.counter.i, 0, rFeel), lo: 0.6, vol: 1.25 };
      } else if (kind === 'i' && band.counter) {
        var hint = notes.filter(function (n) { return n.s < perBar; }).map(function (n) {
          var c = {};
          for (var x in n) c[x] = n[x];
          c.s += (bars - 1) * perBar;
          return c;
        });
        S.counter = { notes: sung(hint, 0, band.counter.i, 0, rFeel), lo: 0.6 };
      }
      sections[id] = S;
      order.push(id);
      total += bars * barSec;
    }
    /* two or three notes that lead into the tune, borrowed from its last bar's rest */
    function lift(lead, notes, inst) {
      var end = 0, first = notes[0].m, move = 12 * Math.round(((HOME[inst] || 72) - sing) / 12), gap = div % 3 === 0 && div > 3 ? 2 : Math.max(1, div / 2),
        l = 8 * perBar;
      lead.forEach(function (n) { end = Math.max(end, n[0] + n[2]); });
      if (l - end < gap * 2.5 || !rFeel.chance(T.pickup) || Math.abs(first - notes[notes.length - 1].m) > 11) return;
      var deg = spell(first + move);
      if (typeof deg === 'number') [-2, -1].forEach(function (d, i) { lead.push([l - gap * (2 - i), deg + d, gap * 0.9, 0.62 + i * 0.06]); });
    }
    make('i', barSec > 3 ? 2 : 4);
    var start = total;
    for (var q = 0; q < 24; q++) {
      var kind = run[q % run.length];
      make(kind, kind === 'c' && barSec > 1.6 ? 4 : 8);
      if (total - start >= want && seen.b && kind !== 'c') break;
    }

    var out = { name: name + ' ' + (spec.seed === undefined ? 1 : spec.seed), style: name, bpm: bpm, key: 'C C# D Eb E F F# G Ab A Bb B'.split(' ')[key],
      scale: scaleName, beats: beats, div: div, swing: st.swing || 0, swingOn: st.on || 16,
      room: st.room, echo: st.echo || [0.75, 0.18], instruments: band, kit: st.kit || {}, sections: sections, order: order, loop: 1, gain: st.gain || 1 };
    if (st.pump) out.pump = st.pump;
    if (!TIGHT[name]) out.loose = 6;                            // ms
    if (st.bed) out.bed = st.bed;
    return out;
  };

  /* a band's own groove by name, for songs written by hand: drums: 'samba',
     or 'samba.1' for what its drummer plays in the chorus */
  function grooveOf(text, perBar) {
    var m = /^([a-z]+)(?:\.(\d))?$/i.exec(text) || [], st = own(STYLES, m[1]);
    if (!st || (st.beats || 4) * (st.div || 4) !== perBar) st = perBar === 16 ? STYLES.folk : (perBar === 12 ? STYLES.waltz : null);
    if (!st) return null;
    var D = st.drums, on = D.on[(+m[2] || 0) % D.on.length], out = [];
    [[D.lo, 0, 0.42], [on, 0.42, 9], [D.up, 0.84, 9]].forEach(function (x) {
      var L = { lo: x[1], hi: x[2], late: x[0].late };
      for (var d in x[0]) if (typeof x[0][d] === 'string') { var v = (st.kit || {})[d]; L[v || d] = trimBar(x[0][d]); }
      out.push(L);
    });
    return out;
  }

  /* =================================================================== 6
     THE SMITH keeps the finished voices and has new ones made: in a Worker
     where there is one, otherwise here, one at a time between frames.
     Voices nobody has used for a while make room when memory runs short. */
  var ROOMY = 46e6;                                             // bytes of finished sound worth keeping
  var forge = null;
  function foundry() { return forge || (forge = Foundry()); }

  function Smith(room) {
    this.room = room || ROOMY; this.have = {}; this.queue = []; this.busy = 0; this.bytes = 0; this.clock = 0; this.worker = null; this.how = ''; this.made = 0;
  }
  /* the finished buffer, or null (and it is asked for).  now: make it on the
     spot, whatever it costs */
  Smith.prototype.get = function (name, zone, ctx, now, soon) {
    var key = name + '@' + zone, v = this.have[key];
    if (!v) {
      if (now) { this.keep(key, foundry().make(name, zone, ctx.sampleRate)); v = this.have[key]; }
      else { this.ask(name, zone, ctx ? ctx.sampleRate : 0, soon); return null; }
    }
    if (!v || !v.ch && !v.buf) return null;
    v.used = ++this.clock;
    if (!v.buf) {
      if (!ctx) return null;
      v.buf = ctx.createBuffer(v.ch.length, v.ch[0].length, v.sr);
      for (var c = 0; c < v.ch.length; c++) v.buf.getChannelData(c).set(v.ch[c]);
      v.ch = null;
    }
    return v;
  };
  Smith.prototype.ready = function (name, zone) { return !!this.have[name + '@' + zone]; };
  Smith.prototype.keep = function (key, o) {
    if (!o) { this.have[key] = { bytes: 0, used: this.clock }; return; }
    o.bytes = o.ch.length * o.ch[0].length * 4; o.used = ++this.clock;
    this.have[key] = o; this.bytes += o.bytes; this.made++;
    if (this.bytes > this.room) this.tidy();
  };
  Smith.prototype.tidy = function () {
    var self = this, keys = Object.keys(this.have).sort(function (a, b) { return self.have[a].used - self.have[b].used; });
    for (var i = 0; i < keys.length && this.bytes > this.room * 0.75; i++) {
      if (this.clock - this.have[keys[i]].used < 60) break;
      this.bytes -= this.have[keys[i]].bytes;
      delete this.have[keys[i]];
    }
  };
  Smith.prototype.ask = function (name, zone, rate, soon) {
    var key = name + '@' + zone;
    if (this.have[key]) return;
    for (var i = 0; i < this.queue.length; i++) if (this.queue[i].key === key) { if (soon && i) this.queue.unshift(this.queue.splice(i, 1)[0]); return; }
    this.queue[soon ? 'unshift' : 'push']({ key: key, name: name, zone: zone, rate: rate, out: 0 });
    this.work();
  };
  Smith.prototype.hire = function () {
    var self = this;
    this.how = 'here';
    if (typeof Worker === 'undefined' || typeof Blob === 'undefined' || !global.URL || !URL.createObjectURL) return;
    try {
      var url = URL.createObjectURL(new Blob(['var F=(' + Foundry.toString() +
        ')();onmessage=function(e){var q=e.data,o=F.make(q[1],q[2],q[3]);postMessage([q[0],o],o?o.ch.map(function(x){return x.buffer;}):[]);};'],
        { type: 'text/javascript' }));
      this.worker = new Worker(url);
      this.how = 'worker';
      this.worker.onmessage = function (e) { self.took = 0; self.done(e.data[0], e.data[1]); };
      this.worker.onerror = function (e) { if (e && e.preventDefault) e.preventDefault(); self.fire(); };
    } catch (e) { this.worker = null; this.how = 'here'; }
  };
  /* the worker never came (a strict page, an old phone): do it ourselves */
  Smith.prototype.fire = function () {
    if (this.worker) try { this.worker.terminate(); } catch (e) { /* gone */ }
    this.worker = null; this.how = 'here'; this.busy = 0;
    this.queue.forEach(function (q) { q.out = 0; });
    this.work();
  };
  Smith.prototype.done = function (key, o) {
    this.queue = this.queue.filter(function (q) { return q.key !== key; });
    this.busy = Math.max(0, this.busy - 1);
    if (!this.have[key]) this.keep(key, o);
    this.work();
  };
  Smith.prototype.work = function () {
    var self = this, i, q;
    if (!this.how) this.hire();
    if (this.how === 'worker') {
      // a few at a time, so that something urgent can still go to the front
      for (i = 0; i < this.queue.length && this.busy < 3; i++) if (!this.queue[i].out) {
        q = this.queue[i]; q.out = 1; this.busy++;
        this.worker.postMessage([q.key, q.name, q.zone, q.rate]);
      }
      if (this.busy && !this.watch) this.watch = setTimeout(function look() {
        self.watch = null;
        if (self.how !== 'worker' || !self.busy) return;
        self.took = (self.took || 0) + 1;
        if (self.took > 3) self.fire(); else self.watch = setTimeout(look, 1500);
      }, 1500);
      return;
    }
    if (this.timer || !this.queue.length) return;
    this.timer = setTimeout(function () {
      self.timer = null;
      q = self.queue[0];
      if (q) self.done(q.key, self.have[q.key] ? null : foundry().make(q.name, q.zone, q.rate));
    }, 12);
  };

  /* which of a voice's zones is nearest to a note, and how far to bend it */
  function zoneOf(v, midi) { return PK.clamp(v.lo + Math.round((midi - v.lo) / v.z) * v.z, v.lo, v.lo + Math.floor((v.hi - v.lo) / v.z) * v.z); }

  /* =================================================================== 7
     THE RACK: one context's worth of mixer.

       music -> muffle -> duck -> volume --------------+
       music sends -> (the same three) -> reverb ------+-> glue -> ceiling -> out
       effects -> volume ----------- sends -> reverb --+

     The glue is a gentle compressor; the ceiling is a curve that bends
     instead of breaking, so whatever is thrown at it nothing ever clips. */
  function Rack(ctx, smith, now) {
    this.ctx = ctx; this.smith = smith; this.now = !!now;       // now: offline, make voices on the spot
    this.voices = { music: [], sfx: [] }; this.over = [];
    this.cap = { music: 44, sfx: 30 };
    this.count = { nodes: 0, played: 0, stolen: 0, missed: 0 };
    this.shift = 0;                                             // semitones from C to the song's key, for tuned effects
    this.recent = {}; this.turn = {};
    var self = this;
    function gain(v) { var g = self.gain(v); return g; }
    this.pre = gain(0.7);
    this.glue = ctx.createDynamicsCompressor();
    this.glue.threshold.value = -15; this.glue.knee.value = 12; this.glue.ratio.value = 3.2; this.glue.attack.value = 0.005; this.glue.release.value = 0.16;
    this.trim = gain(0.5);
    this.top = ctx.createWaveShaper();
    this.top.curve = ceiling();
    // nothing below 30 Hz gets as far as the loudspeaker: it is only offset and wasted effort
    var floor = ctx.createBiquadFilter();
    floor.type = 'highpass'; floor.frequency.value = 30; floor.Q.value = 0.6;
    this.pre.connect(floor); floor.connect(this.glue); this.glue.connect(this.trim); this.trim.connect(this.top); this.top.connect(ctx.destination);

    this.rev = gain(1); this.revOut = gain(0.9); this.revOut.connect(this.pre);
    // small speakers: a little less boom, a little more air
    var warm = ctx.createBiquadFilter(), air = ctx.createBiquadFilter();
    warm.type = 'lowshelf'; warm.frequency.value = 130; warm.gain.value = -2.5; air.type = 'highshelf'; air.frequency.value = 2300; air.gain.value = 4;
    warm.connect(air); air.connect(this.pre);
    this.music = this.strip(warm); this.wet = this.strip(this.rev);
    this.sfx = gain(1); this.sfx.connect(this.pre);
    this.sfxWet = gain(1); this.sfxWet.connect(this.rev);
    // effects borrow one of four fixed sends rather than each building its own
    this.sends = [0.10, 0.22, 0.45, 0.9].map(function (k) { var g = gain(k); g.connect(self.sfxWet); return g; });
    this.space('room');
  }
  function ceiling() {
    var n = 2049, c = new Float32Array(n);
    for (var i = 0; i < n; i++) {
      var x = (i / (n - 1) * 2 - 1) * 2, a = Math.abs(x); c[i] = (a < 0.5 ? a : 0.5 + 0.36 * Math.tanh((a - 0.5) / 0.36)) * (x < 0 ? -1 : 1);
    }
    return c;
  }
  Rack.prototype.gain = function (v) { var g = this.ctx.createGain(); g.gain.value = v; this.count.nodes++; return g; };
  Rack.prototype.pan = function (v) {
    var c = this.ctx, p;
    this.count.nodes++;
    if (c.createStereoPanner) { p = c.createStereoPanner(); p.pan.value = PK.clamp(v, -1, 1); return p; }
    p = c.createPanner(); p.panningModel = 'equalpower'; p.setPosition(v, 0, 1 - Math.abs(v)); p.pan = null;
    return p;
  };
  Rack.prototype.strip = function (to) {
    var f = this.ctx.createBiquadFilter(), s = { low: f, duck: this.gain(1), vol: this.gain(1), 'in': f };
    f.type = 'lowpass'; f.frequency.value = this.ctx.sampleRate * 0.49; f.Q.value = 0.3;
    f.connect(s.duck); s.duck.connect(s.vol); s.vol.connect(to);
    return s;
  };
  /* another room: the old one rings out while the new one takes over */
  Rack.prototype.space = function (name) {
    if (!own(foundry().rooms, name)) name = 'hall';
    if (this.small) name = 'room';
    if (this.room === name) { this.wantRoom = null; return; }
    var v = this.smith.get('~' + name, this.ctx.sampleRate, this.ctx, this.now, true);        // a convolver insists on the context's own rate
    if (!v) { if (this.wantRoom !== name) this.wantRoom = name; return; }
    this.wantRoom = null;
    this.room = name;
    var c = this.ctx.createConvolver(), g = this.gain(1), old = this.hall;
    c.normalize = false; c.buffer = v.buf;
    this.rev.connect(c); c.connect(g); g.connect(this.revOut);
    this.hall = { c: c, g: g };
    if (old) {
      try { this.rev.disconnect(old.c); } catch (e) { /* older browsers cannot let go of just one */ }
      setTimeout(function () { try { old.c.disconnect(); old.g.disconnect(); } catch (e) { /* gone */ } }, 3200);
    }
  };
  function glide(param, v, at, sec) {
    param.cancelScheduledValues(at);
    param.setTargetAtTime(v, at, Math.max(0.001, sec / 3));
  }

  /* One voice: a finished buffer, bent to pitch, with its own loudness.
       o: rate, vol, dur (sec; let go then, null rings on), to (where), bend
       (semitones it slides in from), bt (how long that takes), swell, kind
     -> the voice, or null if it is not made yet */
  Rack.prototype.voice = function (name, zone, at, o) {
    var def = foundry().V[name], fx = o.kind !== 'music', v = def && this.smith.get(name, zone, this.ctx, this.now || (fx && def.shot && !def.slow && !def.looped),
      true);
    if (!v) { if (def) this.count.missed++; return null; }
    var c = this.ctx, list = this.voices[fx ? 'sfx' : 'music'], src = c.createBufferSource(), g = c.createGain(), rate = PK.clamp(num(o.rate, 1), 0.05, 16),
      vol = PK.clamp(num(o.vol, 0.5), 0, 4), full = v.buf.duration / rate, end;
    at = Math.max(num(at, c.currentTime), 0);
    src.buffer = v.buf;
    if (o.bend) {
      src.playbackRate.setValueAtTime(rate * Math.pow(2, o.bend / 12), at); src.playbackRate.exponentialRampToValueAtTime(rate, at + (o.bt || 0.08));
    } else src.playbackRate.value = rate;
    var dur = o.dur === null || o.dur === undefined ? (v.loop ? 1 : full) : Math.max(0.01, num(o.dur, 0.2)), held = v.loop || dur < full - 0.02,
      rel = o.rel === undefined ? Math.max(0.02, def.rel) : o.rel, a = o.a === undefined ? def.a : o.a;
    if (v.loop) { src.loop = true; src.loopStart = v.loop[0] / v.sr; src.loopEnd = v.loop[1] / v.sr; }
    if (def.ring && !v.loop && o.rel === undefined) {
      // it rings on after the finger has left, but not for ever: a harp's old notes would use up the voices
      held = false;
      if (!def.shot && o.dur !== undefined && o.dur !== null && o.kind === 'music') {
        dur = dur + 0.35 + Math.min(0.9, dur * 1.5);
        if (dur < full - 0.1) { held = true; rel = 0.3; }
      }
    }
    if (a > 0.0015) { g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + Math.min(a, dur * 0.7)); } else g.gain.setValueAtTime(vol, at);
    // a long note on a voice that can: it leans in, and lets go a little before it ends
    if (o.swell && v.loop && dur > 0.42) { g.gain.linearRampToValueAtTime(vol * 1.14, at + dur * 0.45); g.gain.linearRampToValueAtTime(vol * 0.80, at + dur); }
    if (held) { g.gain.setTargetAtTime(0, at + dur, rel / 3); end = at + dur + rel * 2.2; } else end = at + full;
    src.connect(g); g.connect(o.to);
    src.start(at);
    if (held) src.stop(end + 0.02);
    this.count.nodes += 2; this.count.played++;
    var me = { src: src, g: g, at: at, end: end, vol: vol, name: name, soft: held ? at + dur : at + full * 0.35 };
    if (o.keep) return me;                                      // (a record's crackle is nobody's to steal)
    this.crowd(list, at, fx ? this.cap.sfx : this.cap.music);
    list.push(me);
    return me;
  };
  /* Too many at once: drop the ones that are over, then quiet the one that
     will be missed least -- soft, and well into its fade. */
  Rack.prototype.crowd = function (list, at, cap) {
    var keep = 0, i, v;
    for (i = 0; i < list.length; i++) {
      v = list[i];
      if (v.end + 0.03 > at) list[keep++] = v; else if (v.end + 0.03 < this.ctx.currentTime) v.g.disconnect(); else this.over.push(v);
    }
    list.length = keep;
    for (i = keep = 0; i < this.over.length; i++) { v = this.over[i]; if (v.end + 0.03 < this.ctx.currentTime) v.g.disconnect(); else this.over[keep++] = v; }
    this.over.length = keep;
    while (list.length >= cap) {
      var worst = 0, low = 1e9;
      for (i = 0; i < list.length; i++) {
        v = list[i];
        var left = v.vol * (at > v.soft ? 0.25 : 1) * (v.at > at - 0.05 ? 3 : 1);
        if (left < low) { low = left; worst = i; }
      }
      this.hush(list[worst], at, 0.012);
      list.splice(worst, 1);
      this.count.stolen++;
    }
  };
  Rack.prototype.hush = function (v, at, sec) {
    try { v.g.gain.cancelScheduledValues(at); v.g.gain.setTargetAtTime(0, at, sec / 2); v.src.stop(at + sec * 4); } catch (e) { /* over already */ }
    v.end = Math.min(v.end, at + sec * 4);
  };

  // --------------------------------------------------------------- the deck
  function bedOf(song) { var b = own(LOOPS, song.bed); return b ? b[0] : null; }
  /* What one song needs of the rack: a channel for each part, an echo in
     time with it, and a finger on the list of events. */
  function Deck(rack, song, at, base) {
    var c = rack.ctx, self = this, p, beat = song.beat, e = Array.isArray(song.echo) ? song.echo : [num(song.echo, 0.75), 0.18];
    this.rack = rack; this.song = song; this.t0 = at; this.base = base || 0; this.i = 0; this.lap = 0; this.k = 1; this.bar = -1; this.late = 0; this.parts = {};
    this.shush = {};
    this.out = rack.gain(1); this.wet = rack.gain(1);
    this.out.connect(rack.music['in']); this.wet.connect(rack.wet['in']);
    // the echo crosses from side to side, a little duller each time
    this.echo = rack.gain(num(e[1], 0.18) > 0 ? 1 : 0);
    var sec = PK.clamp(num(e[0], 0.75) * beat, 0.05, 3.9), d1 = c.createDelay(sec + 0.1), d2 = c.createDelay(sec + 0.1), f = c.createBiquadFilter(),
      back = rack.gain(Math.min(0.6, 0.28 + num(e[1], 0.18) * 0.7)), l = rack.pan(-0.55), r = rack.pan(0.55);
    d1.delayTime.value = d2.delayTime.value = sec;
    f.type = 'bandpass'; f.frequency.value = 1100; f.Q.value = 0.35;
    this.echo.connect(f); f.connect(d1); d1.connect(l); d1.connect(d2); d2.connect(r); d2.connect(back); back.connect(f); l.connect(this.out); r.connect(this.out);
    this.rest = [d1, d2, f, back, l, r];
    this.echoes = num(e[1], 0.18) / 0.18;
    this.pumped = song.song.pump ? rack.gain(1) : null;
    if (this.pumped) this.pumped.connect(this.out);
    function channel(name, o) {
      var g = rack.gain(o.vol * song.gain), pan = o.pan ? rack.pan(o.pan) : null, to = self.pumped && !/^(drums|lead)/.test(name) ? self.pumped : self.out,
        tail2 = pan || g;
      if (pan) g.connect(pan);
      tail2.connect(to);
      if (o.send) { var s = rack.gain(o.send); g.connect(s); s.connect(self.wet); }
      if (o.echo && self.echoes) { var q = rack.gain(Math.min(1, o.echo * self.echoes)); g.connect(q); q.connect(self.echo); }
      self.parts[name] = g;
    }
    for (p in song.parts) channel(p, song.parts[p]);
    channel('drums', ROLES.drums);
    channel('drums-', { vol: ROLES.drums.vol, pan: -0.45, send: ROLES.drums.send }); channel('drums+', { vol: ROLES.drums.vol, pan: 0.45, send: ROLES.drums.send });
    if (bedOf(song.song)) this.bed = rack.voice(bedOf(song.song), 0, Math.max(c.currentTime, at - this.base),
      { vol: 0.16, dur: 1e6, to: this.out, kind: 'music', a: 1, keep: true });
  }
  /* everything up to ``until`` (in the deck's own time), set down in advance */
  Deck.prototype.pump = function (until, from, quiet, goal) {
    var s = this.song, ev = s.ev, e, t;
    for (;;) {
      if (this.i >= ev.length) {
        if (s.once || !ev.length) return;
        this.lap += s.len - s.loopAt;
        for (this.i = 0; this.i < ev.length && ev[this.i].t < s.loopAt - 1e-6; this.i++);
        if (this.i >= ev.length) return;
        this.bar = -1;
      }
      e = ev[this.i]; t = e.t + this.lap;
      if (t >= until) return;
      this.i++;
      if (e.bar !== this.bar) this.latch(e.bar, goal, quiet || t < from);
      if (quiet || t < from) { if (!quiet && t < from - 0.001) this.late++; continue; }
      if (this.k < e.lo || this.k >= e.hi) continue;
      this.fire(e, this.t0 + t - this.base);
    }
  };
  /* A new bar: the band may now be asked for more, or for less.  At most two
     thirds of the way in one bar, so the groove arrives before the tune. */
  Deck.prototype.latch = function (bar, goal, quiet) {
    var was = this.k;
    this.bar = bar;
    if (goal === undefined || goal === was) return;
    this.k = goal > was ? Math.min(goal, was + 0.67) : Math.max(goal, was - 0.67);
    if (!quiet && this.k - was > 0.25 && this.k > 0.5 && this.lap + bar > 0) {
      var b = this.song.bars[bar];
      if (b) this.fire({ p: 'drums', i: this.song.lift, v: 0.55, n: null, d: 1 }, this.t0 + this.lap + b.t - this.base);
    }
  };
  Deck.prototype.fire = function (e, at) {
    var r = this.rack, V = foundry().V, v = V[e.i], to = this.parts[e.p] || this.parts.drums, got;
    if (!v) return;
    if (e.n === null || e.n === undefined) {
      // a drum: never quite the same twice
      var n = this.shush[e.i + '#'] = ((this.shush[e.i + '#'] || 0) + 1) % v.n, choke = CHOKE[e.i], open = choke && this.shush[choke];
      if (open && open.end > at) r.hush(open, at, 0.02);
      var luck = ((this.i * 7919) % 97) / 97 - 0.5, hard = (e.v < 0.05 ? 0.05 : e.v) * (1 + luck * 0.16);
      if (SIDE[e.i]) to = this.parts[SIDE[e.i] < 0 ? 'drums-' : 'drums+'];
      got = r.voice(e.i, n, at, { dur: e.i === 'ride' ? 0.42 : undefined, rel: e.i === 'ride' ? 0.3 : undefined, rate: 1 + luck * 0.022,
        vol: (DRUMS[e.i] || 0.5) * Math.pow(hard, 1.35), to: to, kind: 'music' });
      if (got) this.shush[e.i] = got;
      if (this.pumped && /^kick/.test(e.i) && e.v > 0.4) {
        var g = this.pumped.gain, p = this.song.song.pump; g.setTargetAtTime(1 - p, at, 0.008); g.setTargetAtTime(1, at + 0.07, 0.075);
      }
      return;
    }
    var z = zoneOf(v, e.n), kick = 0.3 + 0.7 * Math.pow(e.v, 1.3), near = (this.k - e.lo);
    // a part that has only just been let in keeps its voice down
    if (e.lo > 0.05 && near < 0.12) kick *= 0.72 + 0.28 * Math.max(0, near / 0.12);
    if (!r.now && !r.smith.ready(e.i, z)) {
      // not made yet: a neighbour, bent further, is better than a hole in the tune
      r.smith.ask(e.i, z, r.ctx.sampleRate, true);
      for (var far = 1; far < 4; far++) {
        if (r.smith.ready(e.i, z - far * v.z)) { z -= far * v.z; break; }
        if (r.smith.ready(e.i, z + far * v.z)) { z += far * v.z; break; }
      }
    }
    r.voice(e.i, z, at, { rate: Math.pow(2, (e.n - z) / 12), vol: kick, dur: e.d, to: to, bend: e.b, bt: e.bt, kind: 'music',
      swell: e.p === 'lead' || e.p === 'counter' });
  };
  /* notes that began before we came in and should still be sounding */
  Deck.prototype.join = function (now) {
    for (var i = Math.max(0, this.i - 60); i < this.i; i++) {
      var e = this.song.ev[i], t = e.t + this.lap, left = t + e.d - now, v = foundry().V[e.i];
      if (e.n !== null && v && v.hold && left > 0.35 && t < now && this.k >= e.lo && this.k < e.hi) {
        var x = {}; for (var k in e) x[k] = e[k];
        x.d = left; x.b = 0;
        this.fire(x, this.t0 + now - this.base + 0.02);
      }
    }
  };
  Deck.prototype.fade = function (sec, to) {
    var t = this.rack.ctx.currentTime;
    glide(this.out.gain, to || 0, t, sec); glide(this.wet.gain, to || 0, t, sec);
  };
  Deck.prototype.free = function () {
    if (this.gone) return;
    this.gone = true;
    var off = [this.out, this.wet, this.echo, this.pumped].concat(this.rest);
    if (this.bed) this.rack.hush(this.bed, this.rack.ctx.currentTime, 0.05);
    for (var p in this.parts) off.push(this.parts[p]);
    off.forEach(function (n) { if (n) try { n.disconnect(); } catch (e) { /* gone */ } });
  };

  /* =================================================================== 8
     EFFECTS.  One Shot is one playing of one effect: a little bench of tools
     with the time, the pitch and the loudness it was asked for built in.
     This is the ``s`` a world's own effects are handed (sound.register):

       s.tone({n: midi or f: Hz, to: Hz | up: semitones, glide: sec, path:
               [[sec, Hz], ...], dur, a, hold, vol, type: 'sine' 'triangle'
               'square' 'sawtooth', vib: [per sec, cents], lp hp or bp: Hz |
               [from, to], q})
       s.noise({f: Hz | [from, to] | [[sec, Hz], ...], kind: 'bp' 'lp' 'hp',
               q, dur, a, hold, vol, color: 'white' 'pink' 'brown'})
       s.fm({n | f, to | up, ratio, index, end, dur, vol})   bells, zaps, growls
       s.note(instrument, midi, {dur, vol, bend: semitones, bt: sec})
       s.run(instrument, [midi, null, ...], {gap, dur, vol, fall})
       s.pluck({n, inst})   s.hit(name, {n: semitones, rate, vol, dur, v: which
               take, wob: how much luck}): any drum, and glass shards plank
               anvil tin china rubble crunch wet paper gravel grass click latch
               creak blast thunder tyres steam zip sprang, the creatures and the
               crowds;  s.kick() s.snare() s.hat() s.clap() s.tom() ... likewise
       s.rnd(a, b)  s.pick(list)  s.chance(p)  s.step  (the rung asked for)
     Every one takes at: seconds from the start of the effect, sample-exact;
     dur is the whole length, a the attack.  vol 0.3 is an ordinary layer.
     Midi notes written in C come out in whatever key the music is in, if the
     effect is registered with {tuned: true}; the other things it can be
     registered with: wet (reverb, 0..1), duck: [how much, sec] the music, gap
     (sec: closer repeats are dropped), max (at once), own (it reads s.step
     itself, and is not moved up the ladder by it).  The function is also run
     beforehand, with a stand-in for s, to learn which voices it will want: it
     should do nothing but make its sound. */
  var LADDER = [0, 2, 4, 7, 9];
  function rung(n) {
    n = Math.max(0, Math.round(n));
    if (n > 14) n = 10 + (n - 10) % 5;                          // the top octave goes round, rather than up through the ceiling
    return LADDER[n % 5] + 12 * Math.floor(n / 5);
  }

  function Shot(rack, name, at, o, def) {
    this.rack = rack; this.name = name; this.at0 = at; this.o = o; this.step = num(o.step, 0); this.list = []; this.end = at;
    this.shift = def.tuned ? rack.shift : 0;
    var semis = num(o.pitch, 0) + (def.own ? 0 : rung(this.step)), rate = PK.clamp(num(o.rate, 1), 0.1, 8);
    this.k = Math.pow(2, semis / 12) * rate; this.slow = 1 / rate; this.semis = semis + 12 * Math.log(rate) / Math.LN2;
    this.vol = PK.clamp(num(o.vol, 1), 0, 2) * (def.vol || 1) * (own(TRIM, name) || 1);
    this.out = rack.gain(1);
    var p = num(o.pan, 0), pan = p ? rack.pan(p) : null, last = pan || this.out;
    if (pan) this.out.connect(pan);
    last.connect(rack.sfx);
    var wet = o.wet === undefined ? def.wet : num(o.wet, 0);
    if (wet) last.connect(rack.sends[wet < 0.16 ? 0 : (wet < 0.33 ? 1 : (wet < 0.7 ? 2 : 3))]);
    this.last = last;
  }
  Shot.prototype.rnd = function (a, b) { return a + (b - a) * Math.random(); };
  Shot.prototype.pick = function (l) { return l[Math.floor(Math.random() * l.length)]; };
  Shot.prototype.chance = function (p) { return Math.random() < p; };
  Shot.prototype.when = function (o) { return this.at0 + Math.max(0, num(o.at, 0)) * this.slow; };
  Shot.prototype.hz = function (o, d) {
    return PK.clamp((o.n !== undefined ? 440 * Math.pow(2, (o.n + this.shift - 69) / 12) : num(o.f, d || 440)) * this.k, 16, 17000);
  };
  /* how loud over time, on any gain: up in a, held, then away */
  Shot.prototype.env = function (g, t, o, dur) {
    var v = Math.max(0.0001, num(o.vol, 0.3) * this.vol), a = Math.min(num(o.a, 0.004) * this.slow, dur * 0.8), h = Math.min(num(o.hold, 0) * this.slow, dur - a);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(v, t + a);
    if (h > 0) g.gain.setValueAtTime(v, t + a + h);
    g.gain.exponentialRampToValueAtTime(Math.max(0.00005, v * 0.0015), t + dur);
    if (t + dur > this.end) this.end = t + dur;
  };
  Shot.prototype.seat = function (node, src, t, dur, vol) {
    node.connect(this.out);
    var r = this.rack, me = { src: src, g: node, at: t, end: t + dur, vol: vol, name: this.name, soft: t + dur * 0.4 };
    r.count.nodes += 2; r.count.played++;
    r.crowd(r.voices.sfx, t, r.cap.sfx);
    r.voices.sfx.push(me); this.list.push(me);
    src.start(t); src.stop(t + dur + 0.03);
    return me;
  };
  Shot.prototype.filter = function (kind, f, q, t, dur) {
    var b = this.rack.ctx.createBiquadFilter(), k = this.k, slow = this.slow, top = this.rack.ctx.sampleRate * 0.45;
    this.rack.count.nodes++;
    b.type = { lp: 'lowpass', hp: 'highpass', bp: 'bandpass' }[kind] || 'lowpass';
    b.Q.value = q === undefined ? 0.8 : q;
    var path = Array.isArray(f) ? (Array.isArray(f[0]) ? f : [[0, f[0]], [dur / slow, f[1]]]) : [[0, f]];
    path.forEach(function (p, i) {
      var v = PK.clamp(num(p[1], 1000) * k, 20, top);
      if (i) b.frequency.exponentialRampToValueAtTime(v, t + p[0] * slow); else b.frequency.setValueAtTime(v, t);
    });
    return b;
  };
  Shot.prototype.tone = function (o) {
    var c = this.rack.ctx, t = this.when(o), dur = Math.max(0.012, num(o.dur, 0.2) * this.slow), osc = c.createOscillator(), g = c.createGain(), f = this.hz(o),
      to = o.to ? PK.clamp(o.to * this.k, 16, 17000) : (o.up ? f * Math.pow(2, o.up / 12) : 0);
    osc.type = o.type || 'sine';
    osc.frequency.setValueAtTime(f, t);
    if (o.path) o.path.forEach(function (p) { osc.frequency.exponentialRampToValueAtTime(PK.clamp(p[1] * this.k, 16, 17000), t + p[0] * this.slow); }, this);
    else if (to) osc.frequency.exponentialRampToValueAtTime(to, t + num(o.glide, dur / this.slow) * this.slow);
    if (o.vib) {
      var l = c.createOscillator(), lg = c.createGain();
      l.frequency.value = o.vib[0]; lg.gain.value = o.vib[1]; l.connect(lg); lg.connect(osc.detune); l.start(t); l.stop(t + dur + 0.03);
      if (o.vib[2]) { lg.gain.setValueAtTime(o.vib[1], t); lg.gain.exponentialRampToValueAtTime(Math.max(0.01, o.vib[1] * o.vib[2]), t + dur); }
      this.rack.count.nodes += 2;
    }
    this.env(g, t, o, dur);
    if (o.lp || o.hp || o.bp) {
      var b = this.filter(o.lp ? 'lp' : (o.hp ? 'hp' : 'bp'), o.lp || o.hp || o.bp, o.q, t, dur); osc.connect(b); b.connect(g);
    } else osc.connect(g);
    this.seat(g, osc, t, dur, num(o.vol, 0.3) * this.vol);
    return this;
  };
  Shot.prototype.noise = function (o) {
    var c = this.rack.ctx, t = this.when(o), dur = Math.max(0.012, num(o.dur, 0.2) * this.slow), src = c.createBufferSource(), g = c.createGain(),
      b = this.filter(o.kind || 'bp', o.f === undefined ? 1500 : o.f, o.q, t, dur);
    src.buffer = this.rack.hiss(o.color); src.loop = true;
    this.env(g, t, o, dur);
    src.connect(b); b.connect(g);
    src.loopStart = 0; src.loopEnd = src.buffer.duration;
    this.seat(g, src, t, dur, num(o.vol, 0.3) * this.vol);
    return this;
  };
  Shot.prototype.fm = function (o) {
    var c = this.rack.ctx, t = this.when(o), dur = Math.max(0.012, num(o.dur, 0.3) * this.slow), a = c.createOscillator(), m = c.createOscillator(), d = c.createGain(),
      g = c.createGain(), f = this.hz(o), r = num(o.ratio, 2), i = num(o.index, 3), to = o.to ? o.to * this.k : (o.up ? f * Math.pow(2, o.up / 12) : 0);
    a.frequency.setValueAtTime(f, t); m.frequency.setValueAtTime(f * r, t);
    if (to) {
      a.frequency.exponentialRampToValueAtTime(PK.clamp(to, 16, 17000), t + dur); m.frequency.exponentialRampToValueAtTime(PK.clamp(to * r, 16, 19000), t + dur);
    }
    d.gain.setValueAtTime(i * f, t); d.gain.exponentialRampToValueAtTime(Math.max(0.01, num(o.end, 0.05) * f), t + dur);
    m.connect(d); d.connect(a.frequency); a.connect(g);
    m.start(t); m.stop(t + dur + 0.03);
    this.rack.count.nodes += 2;
    this.env(g, t, o, dur);
    this.seat(g, a, t, dur, num(o.vol, 0.3) * this.vol);
    return this;
  };
  /* any finished voice: a drum, a break, a creature.  n moves it by
     semitones, v picks the version (or one is drawn) */
  Shot.prototype.hit = function (name, o) {
    o = o || {};
    name = own(ALIAS, name) || name;
    var V = foundry().V[name];
    if (!V) return this;
    var last = this.rack.turn[name], v = o.v === undefined ? Math.floor(Math.random() * V.n) : o.v % V.n;
    if (o.v === undefined && V.n > 1 && v === last) v = (v + 1) % V.n;                      // never the same one twice running
    this.rack.turn[name] = v;
    var t = this.when(o), wob = o.wob === undefined ? 0.035 : o.wob;
    var me = this.rack.voice(name, V.shot ? v : V.lo, t, { rate: this.k * num(o.rate, 1) * Math.pow(2, num(o.n, 0) / 12) * (1 + (Math.random() - 0.5) * 2 * wob),
      vol: num(o.vol, 0.5) * this.vol, dur: o.dur === undefined ? undefined : o.dur * this.slow, rel: o.dur === undefined ? undefined : num(o.rel, 0.06), a: o.a,
      to: this.out, kind: 'sfx' });
    if (me) { this.list.push(me); this.end = Math.max(this.end, me.end); }
    return this;
  };
  ['kick', 'snare', 'hat', 'clap', 'rim', 'tom', 'crash', 'shaker', 'cowbell',
    'taiko'].forEach(function (n) { Shot.prototype[n] = function (o) { return this.hit(n, o); }; });
  /* a note on one of the band's instruments */
  Shot.prototype.note = function (inst, midi, o) {
    o = o || {};
    var V = foundry().V[inst], m = midi + this.shift + this.semis;
    if (!V || V.shot || !(m === m)) return this;
    while (m > V.hi + 7) m -= 12;
    while (m < V.lo - 7) m += 12;
    var z = zoneOf(V, m), t = this.when(o), me = this.rack.voice(inst, z, t,
      { rate: Math.pow(2, (m - z) / 12), vol: num(o.vol, 0.7) * this.vol, dur: o.dur === undefined ? (V.hold ? 0.2 : undefined) : o.dur * this.slow, bend: o.bend,
      bt: o.bt, rel: o.rel, a: o.a, to: this.out, kind: 'sfx' });
    if (me) { this.list.push(me); this.end = Math.max(this.end, me.end); }
    return this;
  };
  Shot.prototype.run = function (inst, notes, o) {
    o = o || {};
    var gap = num(o.gap, 0.06), at = num(o.at, 0), vol = num(o.vol, 0.7), i;
    for (i = 0; i < notes.length; i++) if (notes[i] !== null) this.note(inst, notes[i],
      { at: at + i * gap, dur: o.dur, vol: vol * (o.fall ? Math.pow(o.fall, i) : 1), bend: o.bend, bt: o.bt, rel: o.rel });
    return this;
  };
  Shot.prototype.pluck = function (o) { return this.note(o.inst || 'pluck', o.n === undefined ? 69 + 12 * Math.log(num(o.f, 440) / 440) / Math.LN2 : o.n, o); };
  Shot.prototype.stop = function (sec) {
    var t = this.rack.ctx.currentTime, r = this.rack;
    this.list.forEach(function (v) { if (v.end > t) r.hush(v, t, num(sec, 0.05)); });
  };
  /* two seconds of white, pink and brown noise, shared by everybody */
  Rack.prototype.hiss = function (color) {
    color = color === 'pink' || color === 'brown' ? color : 'white';
    var all = Rack.noise || (Rack.noise = {}), b = all[color];
    if (b) return b;
    var n = 44100 * 2, x, i, y = 0, p = [0, 0, 0], w, peak = 0;
    b = all[color] = this.ctx.createBuffer(1, n, 44100);
    x = b.getChannelData(0);
    for (i = 0; i < n; i++) {
      w = Math.random() * 2 - 1;
      if (color === 'brown') { y = (y + 0.02 * w) / 1.02; w = y * 3.5; }
      else if (color === 'pink') {
        p[0] = 0.99765 * p[0] + w * 0.0990460; p[1] = 0.963 * p[1] + w * 0.2965164; p[2] = 0.57 * p[2] + w * 1.0526913; w = (p[0] + p[1] + p[2] + w * 0.1848) * 0.22;
      }
      x[i] = w; peak = Math.max(peak, Math.abs(w));
    }
    for (i = 0; i < 400; i++) x[i] = x[i] * i / 400 + x[n - 400 + i] * (1 - i / 400);       // the join
    b = all[color];
    return b;
  };

  /* what brings each effect to the loudness it should have beside the music
     (measured: soundcheck.js --only effects --trims) */
  var FX = Object.create(null), TRIM = {
    ui: 2.62, click: 2.6, ok: 1.27, back: 0.8, tick: 2.17, count: 0.9, go: 0.98, beep: 0.95, alarm: 0.95, buzz_wrong: 0.98, error: 0.76, whistle: 0.69, stamp: 1.3,
      page: 0.59, paper: 0.53,
    typewriter: 1.4, camera: 1.6, clapper: 1.64, tape_rewind: 0.51, cash: 1.12, coin: 1.15, gem: 0.72, pickup: 0.98, star: 0.89, perfect: 1.33, great: 1.48, good: 1.36,
      miss: 2.37, merge: 0.82,
    grow: 1.23, shrink: 1.32, powerup: 1.88, powerdown: 3.2, magnet: 0.93, shield: 1.26, magic: 1, sparkle: 1.07, chime: 1.32, ding: 1.48, bell: 1.46, teleport: 1.45,
      reveal: 1.12, secret: 1.2,
    pop: 1.15, pop2: 0.93, bubble: 2.26, bloop: 2.09, plop: 2.48, gulp: 1.51, boing: 0.81, spring: 0.86, jump: 1.14, double_jump: 1.38, land: 1.94, land_soft: 1.98,
      slide: 1.02, whoosh: 1.23,
    whoosh_big: 1.15, swipe: 2.29, slice: 2.29, combo_break: 1.53, near_miss: 1.58, stretch: 2.02, tension: 1.55, snap: 1.7, release: 1.12, thud: 1.46, crash: 1.8,
      smash: 1.16, brick: 3.2,
    glass: 1.29, wood: 1.91, metal: 1.75, clang: 1.46, drum: 0.84, cymbal: 1.14, gong: 1.08, knock: 1.14, splat: 0.93, splash: 1.84, crunch: 0.36, munch: 0.37,
      plate: 2.24, plate_smash: 1.8,
    dice: 1.48, hurt: 3.2, lose_life: 2.21, footstep: 3.1, footstep_grass: 0.76, footstep_metal: 1.37, dig: 1.14, dig_stone: 2.45, dig_metal: 1.82, zap: 1.86,
      laser: 2.37, freeze: 1.06,
    thaw: 1.06, fire: 1.95, explode: 1, firework: 0.74, rocket: 1.04, wind_gust: 2.43, thunder: 1, steam: 0.51, vacuum: 2.02, clockwork: 1.32, honk: 1.19,
      honk_big: 1.16, squeal_tyres: 0.77,
    brush: 1.35, rope: 0.65, creak: 0.58, door: 0.68, trapdoor: 1.19, curtain: 0.6, roll: 1.16, meow: 0.4, quack: 0.74, moo: 0.58, woof: 0.67, squeak: 0.46,
      ghost: 0.45, dragon: 0.58,
    applause: 1.76, applause_small: 1.7, cheer: 0.92, gasp: 0.72, laugh: 1.3, boo: 0.85, win: 1.15, lose: 1.04, record: 1.07
  };
  /* name, how, {tuned, own (it reads s.step itself), wet, duck: [how much, sec], gap, max, vol, uses} */
  function fx(names, make, o) { names.split(' ').forEach(function (n) { FX[n] = { make: make, o: o || {} }; }); }

  // ------------------------------------------------------------ the panel
  fx('ui click', function (s) { s.hit('click', { vol: 0.5, rate: 0.9 }).tone({ f: 1150, to: 1420, dur: 0.035, vol: 0.10 }); });
  fx('ok', function (s) {
    s.note('marimba', 79, { vol: 0.55 }).note('marimba', 84, { at: 0.07, vol: 0.6 }).note('glock', 96, { at: 0.07, vol: 0.12 });
  }, { tuned: true });
  fx('back', function (s) { s.note('marimba', 79, { vol: 0.5 }).note('marimba', 72, { at: 0.07, vol: 0.5 }); }, { tuned: true });
  fx('tick', function (s) { s.hit('block_hi', { n: Math.min(14, s.step), vol: 0.5, wob: 0.004 }); }, { own: true });
  fx('count', function (s) {
    s.note('marimba', 72, { vol: 0.8 }).tone({ n: 72, type: 'triangle', dur: 0.16, vol: 0.14 }).hit('stick', { vol: 0.4 });
  }, { tuned: true });
  fx('go', function (s) {
    s.run('marimba', [84, 88, 91, 96], { gap: 0.018, vol: 0.55 }).tone({ n: 84, type: 'triangle', hold: 0.08, dur: 0.42, vol: 0.13 })
      .tone({ n: 91, type: 'triangle', hold: 0.08, dur: 0.42, vol: 0.09 }).hit('crash', { vol: 0.22, rate: 1.25 })
      .noise({ f: [600, 5200], dur: 0.22, a: 0.10, vol: 0.10 });
  }, { tuned: true, wet: 0.2 });
  fx('beep', function (s) { s.tone({ f: 988, dur: 0.11, hold: 0.06, vol: 0.22 }).tone({ f: 1976, dur: 0.09, hold: 0.04, vol: 0.05 }); });
  fx('alarm', function (s) {
    for (var i = 0; i < 3; i++) s.tone({ at: i * 0.26, f: 880, type: 'square', lp: 2600, dur: 0.12, hold: 0.09, vol: 0.13 })
      .tone({ at: i * 0.26 + 0.13, f: 659, type: 'square', lp: 2600, dur: 0.12, hold: 0.09, vol: 0.13 });
  });
  fx('buzz_wrong', function (s) {
    s.tone({ f: 156, type: 'sawtooth', lp: 1500, dur: 0.34, hold: 0.24, vol: 0.20 }).tone({ f: 147, type: 'sawtooth', lp: 1500, dur: 0.34, hold: 0.24, vol: 0.20 })
      .tone({ f: 311, type: 'square', lp: 1800, dur: 0.30, hold: 0.2, vol: 0.05 });
  });
  fx('error', function (s) {
    s.note('marimba', 64, { vol: 0.6 }).note('marimba', 58, { at: 0.12, vol: 0.65 }).tone({ f: 233, type: 'triangle', at: 0.12, dur: 0.22, vol: 0.14 });
  });
  fx('whistle', function (s) {
    [2090, 2330].forEach(function (f) { s.tone({ f: f, dur: 0.46, a: 0.015, hold: 0.34, vol: 0.13, vib: [27, 60] }); });
    s.noise({ f: 2300, q: 2.5, dur: 0.44, a: 0.02, hold: 0.32, vol: 0.10 });
  }, { wet: 0.2 });
  fx('stamp', function (s) {
    s.hit('plank', { vol: 0.75, rate: 0.85 }).hit('kick_soft', { vol: 0.35, rate: 1.6 }).noise({ kind: 'lp', f: 1600, dur: 0.06, vol: 0.45 });
  });
  fx('page', function (s) { s.hit('paper', { vol: 0.5, rate: 1.25 }).noise({ f: [[0, 1400], [0.10, 4200], [0.2, 2000]], q: 0.7, a: 0.07, dur: 0.2, vol: 0.12 }); });
  fx('paper', function (s) { s.hit('paper', { vol: 0.6 }).hit('paper', { at: 0.12, vol: 0.45, rate: 0.85 }); });
  fx('typewriter', function (s) {
    s.hit('click', { vol: 0.7, rate: s.rnd(0.75, 0.95) }).hit('stick', { vol: 0.35, rate: s.rnd(0.8, 1.1) }).hit('plank', { at: 0.012, vol: 0.16, rate: 2.4 });
  });
  fx('camera', function (s) {
    s.hit('latch', { vol: 0.55, rate: 1.25 }).noise({ at: 0.03, kind: 'hp', f: 3200, dur: 0.05, vol: 0.14 })
      .noise({ at: 0.13, f: [2400, 1500], q: 3, dur: 0.16, a: 0.02, hold: 0.09, vol: 0.10 });
  });
  fx('clapper', function (s) { s.hit('plank', { vol: 0.8, rate: 1.5 }).hit('plank', { at: 0.004, vol: 0.6, rate: 2.1 }).hit('click', { vol: 0.6 }); }, { wet: 0.2 });
  fx('tape_rewind', function (s) { s.hit('zip', { vol: 0.5 }).hit('latch', { at: 0.76, vol: 0.4 }); });
  fx('cash', function (s) {
    s.hit('latch', { vol: 0.5 }).noise({ at: 0.05, f: [900, 2600], q: 1, dur: 0.09, vol: 0.14 }).run('glock', [98, 103], { at: 0.12, gap: 0.004, vol: 0.42 });
    for (var i = 0; i < 4; i++) s.hit('glass', { at: 0.2 + i * 0.045 + s.rnd(0, 0.02), vol: 0.10, rate: s.rnd(1.2, 1.9) });
  }, { wet: 0.12 });

  // ------------------------------------------------------- good things
  /* The ones that climb are built on C and G: moved up the five-note ladder, a
     fifth never leaves the key, where any other pair soon would. */
  fx('coin', function (s) {
    s.note('glock', 84, { vol: 0.42, dur: 0.08 }).note('glock', 91, { at: 0.055, vol: 0.55 }).tone({ n: 96, at: 0.055, dur: 0.16, vol: 0.05, type: 'triangle' })
      .hit('click', { vol: 0.12, rate: 1.7 });
  }, { tuned: true, gap: 0.03 });
  fx('gem', function (s) {
    s.run('celesta', [84, 91, 96], { gap: 0.045, vol: 0.55 }).noise({ kind: 'hp', f: 7000, a: 0.03, dur: 0.34, vol: 0.05 })
      .note('glock', 103, { at: 0.13, vol: 0.12 });
  }, { tuned: true, wet: 0.2 });
  fx('pickup', function (s) {
    s.note('kalimba', 72, { vol: 0.6 }).tone({ f: 540, to: 1080, type: 'triangle', dur: 0.10, vol: 0.13 }).note('kalimba', 79, { at: 0.05, vol: 0.5 });
  }, { tuned: true });
  fx('star', function (s) {
    var n = PK.clamp(Math.round(s.step) || 1, 1, 3), up = [84, 88, 91, 96, 100, 103].slice(0, 2 + n + (n > 2 ? 1 : 0));
    s.run('glock', up, { gap: 0.062, vol: 0.5 }).run('celesta', up.map(function (m) { return m - 12; }), { gap: 0.062, vol: 0.35 });
    var t = (up.length - 1) * 0.062;
    s.noise({ kind: 'hp', f: 6500, a: 0.05, dur: 0.3 + 0.2 * n, at: t * 0.6, vol: 0.05 + 0.02 * n });
    if (n > 1) s.run('strings', [60, 67, 72, 76], { at: t, gap: 0, dur: 0.28 + 0.1 * n, vol: 0.18 });
    if (n > 2) s.hit('crash', { at: t, vol: 0.32 }).run('trumpet', [72, 76, 79], { at: t, gap: 0, dur: 0.45, vol: 0.26 }).note('timp', 60, { at: t, vol: 0.5 });
  }, { own: true, tuned: true, wet: 0.4, duck: [0.35, 0.5] });
  fx('perfect', function (s) {
    s.run('glock', [84, 91, 96], { gap: 0.024, vol: 0.42 }).note('marimba', 72, { vol: 0.5 }).hit('clap', { vol: 0.12 })
      .noise({ kind: 'hp', f: 7000, dur: 0.22, a: 0.01, vol: 0.07 });
  }, { tuned: true, wet: 0.2 });
  fx('great', function (s) { s.run('glock', [84, 91], { gap: 0.026, vol: 0.38 }).note('marimba', 72, { vol: 0.45 }); }, { tuned: true, wet: 0.12 });
  fx('good', function (s) { s.note('marimba', 79, { vol: 0.55 }).note('marimba', 67, { vol: 0.3 }); }, { tuned: true });
  fx('miss', function (s) {
    s.hit('conga_mute', { vol: 0.6, rate: 0.9 }).hit('plank', { vol: 0.2, rate: 0.9 }).tone({ f: 330, to: 175, type: 'triangle', dur: 0.18, vol: 0.18 });
  });
  fx('merge', function (s) {
    s.tone({ f: 260, to: 540, dur: 0.12, vol: 0.20 }).run('kalimba', [72, 79], { at: 0.05, gap: 0.03, vol: 0.62 }).note('marimba', 60, { at: 0.05, vol: 0.4 })
      .hit('wet', { vol: 0.08, rate: 1.6 });
  }, { tuned: true, wet: 0.12 });
  fx('grow', function (s) {
    s.tone({ f: 190, to: 520, dur: 0.42, a: 0.03, vol: 0.20, type: 'triangle', vib: [11, 60] }).run('marimba', [60, 64, 67, 72], { gap: 0.09, vol: 0.4 });
  }, { tuned: true });
  fx('shrink', function (s) {
    s.tone({ f: 620, to: 210, dur: 0.38, a: 0.02, vol: 0.18, type: 'triangle', vib: [13, 60] }).run('marimba', [72, 67, 64, 60], { gap: 0.08, vol: 0.38 });
  }, { tuned: true });
  fx('powerup', function (s) {
    s.run('pulse', [60, 64, 67, 72, 76, 79, 84], { gap: 0.045, dur: 0.05, vol: 0.30 }).run('glock', [84, 88, 91, 96], { at: 0.18, gap: 0.05, vol: 0.28 })
      .tone({ f: 260, to: 1560, dur: 0.42, a: 0.05, vol: 0.10, type: 'sawtooth', lp: [600, 4200] })
      .noise({ kind: 'hp', f: 6000, at: 0.3, a: 0.05, dur: 0.4, vol: 0.06 });
  }, { tuned: true, wet: 0.2, duck: [0.25, 0.4] });
  fx('powerdown', function (s) {
    s.tone({ f: 880, to: 110, dur: 0.6, vol: 0.13, type: 'sawtooth', lp: [3000, 300] }).run('pulse', [79, 74, 69, 62, 55], { gap: 0.075, dur: 0.07, vol: 0.26 });
  }, { tuned: true });
  fx('magnet', function (s) {
    s.fm({ f: 92, up: 12, ratio: 2, index: 2, end: 4, a: 0.05, hold: 0.2, dur: 0.55, vol: 0.20 })
      .tone({ f: 184, to: 380, type: 'sawtooth', lp: 1100, dur: 0.5, a: 0.08, hold: 0.15, vol: 0.10, vib: [22, 120] }).hit('anvil', { at: 0.42, vol: 0.14, rate: 1.9 });
  });
  fx('shield', function (s) {
    s.run('halo', [60, 67, 72, 79], { gap: 0.02, dur: 0.3, vol: 0.32 }).tone({ f: 280, to: 640, dur: 0.4, a: 0.12, vol: 0.12 })
      .noise({ f: [900, 3600], a: 0.15, dur: 0.45, q: 1.6, vol: 0.10 }).note('glock', 91, { at: 0.18, vol: 0.18 });
  }, { tuned: true, wet: 0.4 });
  fx('magic', function (s) {
    s.run('harp', [60, 64, 67, 71, 74, 79, 83, 86, 91], { gap: 0.038, vol: 0.45 }).run('glock', [91, 95, 98, 103], { at: 0.30, gap: 0.06, vol: 0.22, fall: 0.85 })
      .noise({ kind: 'hp', f: 6500, at: 0.1, a: 0.25, dur: 0.7, vol: 0.06 });
  }, { tuned: true, wet: 0.4 });
  fx('sparkle', function (s) {
    for (var i = 0; i < 5; i++) s.note('glock', s.pick([91, 93, 96, 98, 100, 103]), { at: i * 0.055 + s.rnd(0, 0.03), vol: s.rnd(0.12, 0.3) });
  }, { tuned: true, wet: 0.4 });
  fx('chime', function (s) {
    var l = [105, 103, 100, 98, 96, 93, 91, 88];
    for (var i = 0; i < 8; i++) s.note('glock', l[i], { at: i * 0.075 + s.rnd(0, 0.03), vol: s.rnd(0.16, 0.34) });
  }, { tuned: true, wet: 0.4 });
  fx('ding', function (s) { s.note('glock', 96, { vol: 0.6 }).hit('triangle', { vol: 0.10, dur: 0.4, rel: 0.2 }); }, { tuned: true, wet: 0.12 });
  fx('bell', function (s) { s.note('bell', 67, { vol: 0.8 }); }, { tuned: true, wet: 0.3 });
  fx('teleport', function (s) {
    s.fm({ f: 420, to: 1700, ratio: 1.5, index: 4, end: 0.4, dur: 0.34, a: 0.02, vol: 0.16 })
      .fm({ at: 0.24, f: 1900, to: 620, ratio: 2.01, index: 3, end: 0.1, dur: 0.42, vol: 0.14 }).run('celesta', [96, 91, 88, 84], { at: 0.22, gap: 0.05, vol: 0.28 })
      .noise({ f: [[0, 700], [0.24, 5000], [0.6, 900]], a: 0.2, dur: 0.6, vol: 0.09 });
  }, { tuned: true, wet: 0.4 });
  fx('reveal', function (s) {
    s.run('harp', [55, 60, 64, 67, 72, 76, 79, 84, 88], { gap: 0.045, vol: 0.45 }).run('strings', [60, 64, 67, 72], { at: 0.36, gap: 0, dur: 0.75, vol: 0.24 })
      .run('glock', [96, 100, 103], { at: 0.42, gap: 0.07, vol: 0.30 }).hit('swell', { rate: 3.4, vol: 0.22 }).hit('crash', { at: 0.42, vol: 0.20 });
  }, { tuned: true, wet: 0.4, duck: [0.5, 0.9] });
  fx('secret', function (s) {
    s.run('celesta', [79, 74, 78, 83, 90], { gap: 0.125, vol: 0.6 }).run('harp', [67, 62, 66, 71, 78], { gap: 0.125, vol: 0.4 })
      .run('halo', [66, 71, 78], { at: 0.5, gap: 0, dur: 0.5, vol: 0.20 }).noise({ kind: 'hp', f: 7500, at: 0.45, a: 0.12, dur: 0.6, vol: 0.05 });
  }, { tuned: true, wet: 0.5, duck: [0.5, 1] });

  // ----------------------------------------------- bouncing about
  fx('pop', function (s) {
    s.tone({ f: s.rnd(400, 450), to: 1180, glide: 0.035, hold: 0.02, dur: 0.07, vol: 0.32 }).hit('click', { vol: 0.35, rate: 1.1 });
  }, { gap: 0.02 });
  fx('pop2', function (s) {
    s.tone({ f: s.rnd(270, 310), to: 760, glide: 0.045, hold: 0.025, dur: 0.09, vol: 0.34 }).tone({ f: 1300, to: 600, dur: 0.02, vol: 0.14 })
      .hit('click', { vol: 0.2, rate: 0.8 });
  }, { gap: 0.02 });
  fx('bubble', function (s) {
    s.tone({ f: s.rnd(330, 420), to: 900, dur: 0.085, a: 0.012, vol: 0.28 }).tone({ at: 0.075, f: 560, to: 1300, dur: 0.06, a: 0.01, vol: 0.16 });
  });
  fx('bloop', function (s) { s.tone({ f: 300, path: [[0.05, 210], [0.15, 560]], dur: 0.17, a: 0.008, vol: 0.32 }); });
  fx('plop', function (s) {
    s.tone({ f: 250, path: [[0.025, 190], [0.09, 760]], dur: 0.10, vol: 0.34 }).hit('wet', { at: 0.03, vol: 0.14, rate: 1.5 });
  }, { wet: 0.12 });
  fx('gulp', function (s) {
    s.tone({ f: 540, path: [[0.07, 250], [0.13, 400]], dur: 0.14, vol: 0.34 }).tone({ at: 0.15, f: 290, path: [[0.05, 200], [0.13, 680]], dur: 0.14, vol: 0.34 })
      .hit('wet', { at: 0.02, vol: 0.16 });
  });
  fx('boing', function (s) { s.hit('sprang', { vol: 0.5, rate: 1.15, v: 1 }).tone({ f: 150, to: 330, dur: 0.12, vol: 0.18, type: 'triangle' }); });
  fx('spring', function (s) {
    s.hit('sprang', { vol: 0.5, rate: 1.5, v: 0 }).hit('anvil', { vol: 0.06, rate: 2.2 }).noise({ f: [900, 3000], dur: 0.12, a: 0.03, vol: 0.09 });
  });
  fx('jump', function (s) {
    s.tone({ f: 290, to: 680, glide: 0.11, type: 'triangle', dur: 0.17, hold: 0.05, vol: 0.26, a: 0.006 })
      .noise({ f: [700, 2100], dur: 0.12, a: 0.03, q: 0.7, vol: 0.09 });
  });
  fx('double_jump', function (s) {
    s.tone({ f: 430, to: 990, glide: 0.10, type: 'triangle', dur: 0.16, hold: 0.04, vol: 0.24 }).tone({ at: 0.05, f: 860, to: 1500, dur: 0.12, vol: 0.09 })
      .noise({ f: [1200, 4200], dur: 0.17, a: 0.05, q: 0.8, vol: 0.12 });
  });
  fx('land', function (s) { s.hit('stomp', { vol: 0.5, rate: 1.2 }).hit('plank', { vol: 0.5, rate: 1.1 }).noise({ f: [1300, 500], q: 0.6, dur: 0.10, vol: 0.45 }); });
  fx('land_soft', function (s) {
    s.hit('kick_soft', { vol: 0.2, rate: 1.6 }).hit('conga_mute', { vol: 0.36, rate: 1.3 }).noise({ f: [950, 480], q: 0.6, dur: 0.08, vol: 0.40 });
  });
  fx('slide', function (s) {
    s.noise({ f: [[0, 1300], [0.10, 2400], [0.42, 900]], q: 0.7, a: 0.03, hold: 0.12, dur: 0.44, vol: 0.26 })
      .noise({ kind: 'lp', f: 420, a: 0.03, hold: 0.1, dur: 0.36, vol: 0.16 });
  });
  fx('whoosh', function (s) {
    s.noise({ f: [[0, 420], [0.15, 1700], [0.36, 520]], q: 0.9, a: 0.14, dur: 0.38, vol: 0.42 })
      .noise({ f: [[0, 1500], [0.16, 5200], [0.34, 1800]], q: 0.6, a: 0.15, dur: 0.34, vol: 0.12 });
  });
  fx('whoosh_big', function (s) {
    s.noise({ f: [[0, 180], [0.3, 1100], [0.75, 220]], q: 0.8, a: 0.28, dur: 0.8, vol: 0.62, color: 'pink' })
      .noise({ f: [[0, 700], [0.32, 3600], [0.7, 800]], q: 0.6, a: 0.3, dur: 0.72, vol: 0.18 }).tone({ f: 60, to: 110, dur: 0.6, a: 0.25, vol: 0.16 });
  }, { wet: 0.2 });
  fx('swipe', function (s) { s.noise({ f: [[0, 1100], [0.06, 3800], [0.13, 1700]], q: 0.8, a: 0.05, dur: 0.14, vol: 0.30 }); });
  fx('slice', function (s) {
    s.noise({ kind: 'hp', f: [2600, 8500], a: 0.02, dur: 0.13, vol: 0.24 }).tone({ f: s.rnd(3300, 3700), to: 5400, dur: 0.17, a: 0.01, vol: 0.055 })
      .tone({ f: 2200, to: 3500, dur: 0.12, vol: 0.05, type: 'triangle' }).hit('wet', { at: 0.03, vol: 0.10, rate: 1.7 });
  });
  fx('combo_break', function (s) {
    s.hit('glass', { vol: 0.25, rate: 0.7 }).note('twang', 57, { vol: 0.5, dur: 0.22, bend: 9, bt: 0.2 })
      .tone({ f: 520, to: 160, type: 'triangle', dur: 0.32, vol: 0.14 });
  });
  fx('near_miss', function (s) {
    s.noise({ f: [[0, 900], [0.09, 3400], [0.3, 600]], q: 1.1, a: 0.08, dur: 0.32, vol: 0.34 })
      .tone({ at: 0.05, f: 1250, to: 830, dur: 0.24, a: 0.03, vol: 0.06, type: 'triangle' }).note('glock', 98, { at: 0.12, vol: 0.18 });
  }, { tuned: true });
  fx('stretch', function (s) {
    s.tone({ f: 95, to: 260, type: 'sawtooth', bp: [400, 1200], q: 2.2, dur: 0.32, a: 0.03, hold: 0.16, vol: 0.26, vib: [31, 70] })
      .noise({ f: [700, 1700], q: 3, dur: 0.3, a: 0.06, vol: 0.09 });
  });
  fx('tension', function (s) {
    s.note('mute', 48 + Math.min(26, s.step * 1.5), { vol: 0.42, dur: 0.06 }).noise({ f: 700 + 70 * Math.min(20, s.step), q: 5, dur: 0.05, a: 0.008, vol: 0.18 });
  }, { own: true });
  fx('snap', function (s) { s.hit('snap', { vol: 0.6, rate: 1.05 }).note('twang', 52, { vol: 0.35, dur: 0.09 }).tone({ f: 900, to: 180, dur: 0.05, vol: 0.18 }); });
  fx('release', function (s) {
    s.note('twang', 45, { vol: 0.65, dur: 0.3, bend: 7, bt: 0.05 }).tone({ f: 120, to: 170, dur: 0.22, vol: 0.18, vib: [34, 260, 0.1], type: 'triangle' })
      .noise({ f: [[0, 500], [0.12, 2600], [0.34, 700]], a: 0.07, dur: 0.36, vol: 0.28 });
  });

  // -------------------------------------------- hitting and breaking
  fx('thud', function (s) {
    s.hit('kick_soft', { vol: 0.5, rate: 1.2 }).hit('plank', { vol: 0.62, rate: 0.95 }).noise({ f: [1000, 420], q: 0.6, dur: 0.10, vol: 0.55 });
  });
  fx('crash', function (s) {
    s.hit('rubble', { vol: 0.6 }).hit('tin', { vol: 0.45, rate: 0.8 }).hit('tin', { at: 0.06, vol: 0.3, rate: 1.2 }).hit('crash', { vol: 0.22, rate: 0.9 })
      .tone({ f: 120, to: 42, dur: 0.28, vol: 0.34 });
  }, { wet: 0.2, duck: [0.35, 0.4] });
  fx('smash', function (s) {
    s.hit('blast', { vol: 0.5, rate: 1.7, dur: 0.45, rel: 0.3 }).hit('rubble', { vol: 0.65 }).hit('plank', { vol: 0.5, rate: 0.8 });
  }, { wet: 0.2, duck: [0.35, 0.4] });
  fx('brick', function (s) { s.hit('rubble', { vol: 0.65, rate: 1.2 }).hit('plank', { vol: 0.35, rate: 1.3 }); });
  fx('glass', function (s) { s.hit('shards', { vol: 0.62 }).hit('glass', { vol: 0.35 }).hit('click', { vol: 0.4 }); }, { wet: 0.12 });
  fx('wood', function (s) { s.hit('plank', { vol: 0.75 }); });
  fx('metal', function (s) { s.hit('tin', { vol: 0.6 }).tone({ f: 190, to: 130, dur: 0.06, vol: 0.16 }); }, { wet: 0.12 });
  fx('clang', function (s) { s.hit('anvil', { vol: 0.65 }).hit('tin', { vol: 0.2, rate: 0.7 }); }, { wet: 0.2 });
  fx('drum', function (s) {
    s.hit('tom_hi', { vol: 0.75, rate: 1.05 }).hit('conga_lo', { vol: 0.35, rate: 1.3 }).hit('taiko', { vol: 0.2, rate: 1.4 })
      .noise({ f: 1100, q: 0.6, dur: 0.05, vol: 0.4 });
  }, { wet: 0.12 });
  fx('cymbal', function (s) { s.hit('crash', { vol: 0.6 }); }, { wet: 0.12 });
  fx('gong', function (s) { s.hit('gong', { vol: 0.8 }); }, { wet: 0.3, duck: [0.3, 1] });
  fx('knock', function (s) { s.hit('plank', { vol: 0.6, rate: 0.9 }).hit('plank', { at: 0.16, vol: 0.55, rate: 0.93 }); });
  fx('splat', function (s) {
    s.hit('wet', { vol: 0.75, rate: 0.85 }).tone({ f: 170, to: 70, dur: 0.13, vol: 0.28 }).noise({ kind: 'lp', f: [2200, 400], dur: 0.10, vol: 0.22 });
  });
  fx('splash', function (s) {
    s.noise({ f: [2600, 700], q: 0.5, a: 0.006, dur: 0.62, vol: 0.42 }).noise({ kind: 'lp', f: [900, 220], dur: 0.32, vol: 0.36 });
    for (var i = 0; i < 5; i++) s.tone({ at: 0.12 + i * 0.07 + s.rnd(0, 0.04), f: s.rnd(500, 900), up: 9, dur: 0.06, a: 0.01, vol: 0.10 });
  }, { wet: 0.12 });
  fx('crunch', function (s) { s.hit('crunch', { vol: 0.75 }); });
  fx('munch', function (s) { for (var i = 0; i < 3; i++) s.hit('crunch', { at: i * 0.135, vol: 0.55 - i * 0.08, rate: 0.85 + i * 0.08, wob: 0.08 }); });
  fx('plate', function (s) { s.hit('china', { vol: 0.6 }); });
  fx('plate_smash', function (s) {
    s.hit('shards', { vol: 0.5, rate: 0.8 }).hit('china', { vol: 0.5 }).hit('china', { at: 0.05, vol: 0.35, rate: 1.25 }).hit('rubble', { vol: 0.25, rate: 1.7 });
  });
  fx('dice', function (s) {
    var t = 0;
    for (var i = 0; i < 7; i++) {
      s.hit(i % 2 ? 'plank' : 'block_lo', { at: t, vol: 0.42 * Math.pow(0.86, i), rate: s.rnd(1.7, 2.4) }); t += s.rnd(0.045, 0.085) * (1 + i * 0.12);
    }
  });
  fx('hurt', function (s) {
    s.tone({ f: 430, to: 150, type: 'sawtooth', lp: [2600, 600], dur: 0.20, vol: 0.20 }).hit('conga_slap', { vol: 0.45, rate: 0.7 })
      .noise({ kind: 'lp', f: 1200, dur: 0.07, vol: 0.2 });
  });
  fx('lose_life', function (s) {
    s.run('chipsq', [71, 67, 62, 58], { gap: 0.105, dur: 0.10, vol: 0.32 }).note('chipsq', 53, { at: 0.42, dur: 0.34, vol: 0.32, bend: 3, bt: 0.1 })
      .hit('conga_slap', { vol: 0.35, rate: 0.6 });
  }, { tuned: true, duck: [0.4, 0.6] });
  fx('footstep', function (s) {
    s.hit('kick_soft', { vol: 0.10, rate: s.rnd(1.7, 2) }).hit('conga_mute', { vol: 0.16, rate: s.rnd(1.3, 1.6) })
      .noise({ f: s.rnd(900, 1300), q: 0.7, dur: 0.05, vol: 0.30 });
  }, { gap: 0.05 });
  fx('footstep_grass', function (s) { s.hit('grass', { vol: 0.34, wob: 0.12 }); }, { gap: 0.05 });
  fx('footstep_metal', function (s) {
    s.hit('tin', { vol: 0.16, rate: 0.62, wob: 0.06, dur: 0.12 }).hit('kick_soft', { vol: 0.16, rate: 1.9 });
  }, { gap: 0.05, wet: 0.12 });
  fx('dig', function (s) { s.hit('gravel', { vol: 0.6, rate: 0.85 }).hit('kick_soft', { vol: 0.32, rate: 1.4 }); });
  fx('dig_stone', function (s) { s.hit('gravel', { vol: 0.45, rate: 1.15 }).hit('taiko_rim', { vol: 0.5, rate: 1.5 }).hit('stick', { vol: 0.2 }); });
  fx('dig_metal', function (s) {
    s.hit('anvil', { vol: 0.42, rate: 1.35 }).noise({ kind: 'hp', f: 5200, dur: 0.10, vol: 0.09 }).hit('gravel', { vol: 0.2, rate: 1.4 });
  }, { wet: 0.12 });

  // ------------------------------------------------- power and weather
  fx('zap', function (s) {
    s.fm({ f: 1500, to: 130, ratio: 1.41, index: 5, end: 1, dur: 0.19, vol: 0.22 }).noise({ f: [5000, 900], dur: 0.12, vol: 0.18 })
      .tone({ f: 95, type: 'square', lp: 1800, dur: 0.14, vol: 0.10 });
  });
  fx('laser', function (s) { s.tone({ f: 1750, to: 210, type: 'square', lp: [5200, 900], dur: 0.22, vol: 0.13 }).tone({ f: 2600, to: 320, dur: 0.18, vol: 0.12 }); });
  fx('freeze', function (s) {
    s.noise({ kind: 'hp', f: [3000, 9000], a: 0.05, dur: 0.45, vol: 0.13 });
    [103, 98, 100, 95, 93, 96].forEach(function (n, i) { s.note('glock', n, { at: 0.03 + i * 0.045, vol: 0.24 }); });
    s.hit('glass', { at: 0.22, vol: 0.22, rate: 1.3 });
  }, { tuned: true, wet: 0.3 });
  fx('thaw', function (s) {
    s.run('kalimba', [67, 72, 76, 79], { gap: 0.07, vol: 0.45 });
    for (var i = 0; i < 4; i++) s.tone({ at: 0.05 + i * 0.075, f: s.rnd(380, 620), up: 12, dur: 0.07, a: 0.01, vol: 0.13 });
    s.noise({ f: [2600, 600], dur: 0.3, vol: 0.09 });
  }, { tuned: true });
  fx('fire', function (s) {
    s.noise({ f: [[0, 500], [0.10, 1500], [0.55, 420]], q: 0.5, a: 0.05, dur: 0.6, vol: 0.45, color: 'pink' }).hit('crunch', { at: 0.12, vol: 0.18, rate: 1.4 })
      .hit('crunch', { at: 0.28, vol: 0.12, rate: 1.7 }).tone({ f: 70, to: 48, dur: 0.4, vol: 0.18 });
  });
  fx('explode', function (s) { s.hit('blast', { vol: 0.95 }); }, { wet: 0.3, duck: [0.6, 0.9], gap: 0.06 });
  fx('firework', function (s) {
    s.tone({ f: 620, to: 2100, dur: 0.42, a: 0.05, hold: 0.3, vol: 0.07, vib: [19, 50] }).noise({ f: [1500, 4200], q: 2, dur: 0.42, a: 0.1, vol: 0.06 })
      .hit('blast', { at: 0.44, vol: 0.55, rate: 1.6 });
    for (var i = 0; i < 9; i++) s.noise({ at: 0.55 + s.rnd(0, 0.7), f: s.rnd(3000, 7000), q: 1.5, dur: 0.03, vol: s.rnd(0.06, 0.16) });
    s.hit('shards', { at: 0.52, vol: 0.10, rate: 1.7 });
  }, { wet: 0.4, duck: [0.3, 0.6] });
  fx('rocket', function (s) {
    s.noise({ kind: 'lp', f: [[0, 260], [0.35, 1500], [1.3, 420]], q: 0.7, a: 0.12, hold: 0.4, dur: 1.35, vol: 0.62, color: 'pink' })
      .tone({ f: 58, to: 120, type: 'sawtooth', lp: 380, a: 0.1, hold: 0.4, dur: 1.2, vol: 0.20 }).noise({ f: [900, 3800], a: 0.2, dur: 0.9, vol: 0.12 });
  }, { wet: 0.12, duck: [0.3, 0.8] });
  fx('wind_gust', function (s) {
    s.noise({ f: [[0, 300], [0.4, 900], [0.7, 560], [1.1, 260]], q: 1.4, a: 0.35, dur: 1.15, vol: 0.55, color: 'pink' })
      .noise({ f: [[0, 800], [0.45, 1750], [1.0, 700]], q: 6, a: 0.4, dur: 1.05, vol: 0.12 });
  });
  fx('thunder', function (s) { s.hit('thunder', { vol: 0.95 }); }, { wet: 0.4, duck: [0.45, 1.4] });
  fx('steam', function (s) { s.hit('steam', { vol: 0.5 }); });
  fx('vacuum', function (s) {
    s.noise({ f: [[0, 260], [0.42, 2600]], q: 1.6, a: 0.3, dur: 0.48, vol: 0.45 }).tone({ f: 120, to: 520, type: 'sawtooth', lp: 1500, a: 0.2, dur: 0.46, vol: 0.09 })
      .tone({ at: 0.45, f: 300, to: 760, dur: 0.06, vol: 0.24 });
  });
  fx('clockwork', function (s) {
    for (var i = 0; i < 7; i++) s.hit(i % 2 ? 'stick' : 'click', { at: i * 0.058, vol: 0.34, rate: 1.1 + 0.05 * i, wob: 0.02 });
    s.hit('sprang', { at: 0.40, vol: 0.10, rate: 2.4 });
  });
  fx('honk', function (s) {
    [370, 466].forEach(function (f) { s.tone({ f: f, type: 'sawtooth', lp: 2300, q: 2, a: 0.012, hold: 0.17, dur: 0.25, vol: 0.15 }); });
    s.tone({ f: 185, type: 'square', lp: 900, a: 0.01, hold: 0.16, dur: 0.23, vol: 0.06 });
  });
  fx('honk_big', function (s) {
    [155.6, 185, 233].forEach(function (f) { s.tone({ f: f, type: 'sawtooth', lp: 1500, q: 1.4, a: 0.03, hold: 0.62, dur: 0.85, vol: 0.17 }); });
    s.noise({ f: 1100, q: 0.6, a: 0.02, hold: 0.55, dur: 0.75, vol: 0.05 });
  }, { wet: 0.3, duck: [0.25, 0.6] });
  fx('squeal_tyres', function (s) { s.hit('tyres', { vol: 0.42 }).noise({ f: 1900, q: 0.6, a: 0.04, hold: 0.25, dur: 0.55, vol: 0.09 }); });

  // --------------------------------------------- doors, ropes, curtains
  fx('brush', function (s) {
    s.noise({ f: [[0, 2200], [0.08, 3600], [0.19, 1900]], q: 0.7, a: 0.05, dur: 0.21, vol: 0.30 }).noise({ kind: 'lp', f: 700, a: 0.03, dur: 0.14, vol: 0.12 });
  });
  fx('rope', function (s) { s.hit('creak', { vol: 0.32, rate: 1.7, dur: 0.24 }).noise({ f: 900, q: 1.5, a: 0.05, dur: 0.22, vol: 0.14 }); });
  fx('creak', function (s) { s.hit('creak', { vol: 0.6 }); }, { wet: 0.12 });
  fx('door', function (s) {
    s.hit('latch', { vol: 0.45 }).hit('creak', { at: 0.10, vol: 0.26, rate: 1.5, dur: 0.36 }).hit('plank', { at: 0.50, vol: 0.6, rate: 0.62 })
      .hit('kick_soft', { at: 0.50, vol: 0.45, rate: 1.1 });
  }, { wet: 0.2 });
  fx('trapdoor', function (s) {
    s.hit('latch', { vol: 0.6, rate: 0.8 }).hit('plank', { at: 0.07, vol: 0.7, rate: 0.7 }).hit('plank', { at: 0.10, vol: 0.45, rate: 0.95 })
      .noise({ at: 0.1, f: [[0, 1300], [0.4, 260]], a: 0.04, dur: 0.45, vol: 0.24 })
      .tone({ at: 0.1, f: 620, to: 180, dur: 0.42, a: 0.03, vol: 0.10, type: 'triangle' });
  }, { wet: 0.2 });
  fx('curtain', function (s) {
    s.noise({ f: [[0, 900], [0.35, 2300], [0.8, 1000]], q: 0.5, a: 0.25, hold: 0.2, dur: 0.85, vol: 0.34 });
    for (var i = 0; i < 6; i++) s.hit('tin', { at: 0.06 + i * 0.10 + s.rnd(0, 0.03), vol: 0.05, rate: s.rnd(2, 2.6), dur: 0.05 });
  }, { wet: 0.12 });
  fx('roll', function (s) { s.hit('roll', { vol: 0.6, wob: 0 }); });

  // ------------------------------------------ creatures and audiences
  fx('meow', function (s) { s.hit('meow', { vol: 0.55, wob: 0.08 }); });
  fx('quack', function (s) { s.hit('quack', { vol: 0.5, wob: 0.08 }); });
  fx('moo', function (s) { s.hit('moo', { vol: 0.7, wob: 0.06 }); });
  fx('woof', function (s) { s.hit('woof', { vol: 0.6, wob: 0.08 }).hit('woof', { at: 0.24, vol: 0.55, rate: 0.96, wob: 0.03 }); });
  fx('squeak', function (s) { s.hit('squeak', { vol: 0.35, wob: 0.12 }); });
  fx('ghost', function (s) { s.hit('ghost', { vol: 0.55 }); }, { wet: 0.8 });
  fx('dragon', function (s) {
    s.hit('dragon', { vol: 0.85 }).noise({ at: 0.15, kind: 'lp', f: [1500, 300], a: 0.2, dur: 1.0, vol: 0.22, color: 'pink' });
  }, { wet: 0.4, duck: [0.4, 1] });
  fx('applause', function (s) { s.hit('applause', { vol: 0.8, wob: 0.02 }); }, { wet: 0.2 });
  fx('applause_small', function (s) { s.hit('applause_small', { vol: 0.6 }); }, { wet: 0.12 });
  fx('cheer', function (s) { s.hit('cheer', { vol: 0.8 }); }, { wet: 0.3, duck: [0.25, 0.8] });
  fx('gasp', function (s) { s.hit('gasp', { vol: 0.65 }); }, { wet: 0.2 });
  fx('laugh', function (s) { s.hit('laugh', { vol: 0.65 }); }, { wet: 0.2 });
  fx('boo', function (s) { s.hit('boo', { vol: 0.6 }); }, { wet: 0.2 });

  // --------------------------------------------------- the big moments
  fx('win', function (s) {
    s.run('trumpet', [67, 72, 76], { gap: 0.11, dur: 0.09, vol: 0.42 }).run('trumpet', [79, null, 77, 79], { at: 0.33, gap: 0.11, dur: 0.10, vol: 0.46 })
      .note('trumpet', 84, { at: 0.77, dur: 0.75, vol: 0.52 })
      .run('horn', [60, 64, 67], { at: 0.77, gap: 0, dur: 0.75, vol: 0.30 }).run('glock', [84, 88, 91, 96, 100], { at: 0.77, gap: 0.055, vol: 0.32 })
        .note('timp', 48, { vol: 0.55 }).note('timp', 48, { at: 0.77, vol: 0.65 }).note('timp', 43, { at: 0.55, vol: 0.4 }).hit('crash', { at: 0.77, vol: 0.34 })
        .hit('snare_march', { at: 0.66, vol: 0.25 });
  }, { tuned: true, wet: 0.4, duck: [0.7, 1.7], max: 1 });
  fx('lose', function (s) {
    s.run('clarinet', [67, 63, 60], { gap: 0.2, dur: 0.19, vol: 0.42 }).note('bassoon', 55, { at: 0.6, dur: 0.6, vol: 0.55, bend: 2, bt: 0.2 })
      .run('pizz', [48, null, 51, 43], { gap: 0.2, vol: 0.5 }).hit('kick_soft', { at: 0.6, vol: 0.35 });
  }, { tuned: true, wet: 0.3, duck: [0.7, 1.4], max: 1 });
  fx('record', function (s) {
    s.run('trumpet', [72, 72, 72, 76], { gap: 0.10, dur: 0.08, vol: 0.42 }).run('trumpet', [79, 76, 79], { at: 0.42, gap: 0.13, dur: 0.11, vol: 0.45 })
      .note('trumpet', 84, { at: 0.84, dur: 1.0, vol: 0.52 }).run('brass', [60, 64, 67], { at: 0.42, gap: 0, dur: 0.32, vol: 0.24 })
      .run('brass', [60, 67, 72, 76], { at: 0.84, gap: 0, dur: 1.0, vol: 0.26 })
      .run('glock', [84, 88, 91, 96, 100, 103, 108], { at: 0.84, gap: 0.05, vol: 0.32 }).note('timp', 48, { vol: 0.6 }).note('timp', 43, { at: 0.42, vol: 0.6 })
        .note('timp', 48, { at: 0.84, vol: 0.7 }).hit('crash', { at: 0.84, vol: 0.38 }).hit('cheer', { at: 0.95, vol: 0.35 });
  }, { tuned: true, wet: 0.4, duck: [0.75, 2.2], max: 1 });

  // ------------------------------------------------- the ones that go on
  /* name: [voice, loudness, speed] */
  var LOOPS = {
    rolling: ['l_rolling', 0.55, 1], wind: ['l_wind', 0.42, 1], engine: ['l_engine', 0.38, 1], rain: ['l_rain', 0.38, 1], crowd: ['l_murmur', 0.36, 1],
      crowd_excited: ['l_excited', 0.48, 1], party: ['l_party', 0.42, 1],
    river: ['l_river', 0.40, 1], waves: ['l_waves', 0.46, 1], fire: ['l_fire', 0.42, 1], hum: ['l_hum', 0.24, 1], machine: ['l_machine', 0.44, 1],
      siren: ['l_siren', 0.22, 1], birds: ['l_birds', 0.26, 1], night: ['l_night', 0.24, 1],
    bubbles: ['l_bubbles', 0.36, 1], train: ['l_train', 0.44, 1], vacuum: ['l_vacuum', 0.34, 1], skate: ['l_skate', 0.36, 1], drill: ['l_drill', 0.26, 1],
      boil: ['l_boil', 0.36, 1], clock: ['l_clock', 0.34, 1], heart: ['l_heart', 0.6, 1],
    'static': ['l_static', 0.22, 1], copter: ['l_copter', 0.44, 1], jet: ['l_jet', 0.46, 1], vinyl: ['l_vinyl', 0.3, 1], shimmer: ['l_shimmer', 0.24, 1],
      drone: ['l_drone', 0.36, 1]
  };
  var LOOPS2 = { sea: 'waves', ocean: 'waves', crickets: 'night', heartbeat: 'heart', helicopter: 'copter', rocket: 'jet', slide: 'skate', water: 'river',
    motor: 'engine', magic: 'shimmer', snow: 'wind', roll: 'rolling' };
  function Loop(sound, name, o) {
    this.sound = sound; this.name = name; this.spec = own(LOOPS, own(LOOPS2, name) || name); this.on = null; this.over = !this.spec;
    this.vol = 1; this.pitch = 0; this.pan = 0;
    if (this.over) return;
    sound.loops.push(this);
    if (sound.loops.length > 14) sound.loops[0].stop(0.2);
    this.set(o || {});
  }
  Loop.prototype.begin = function () {
    var r = this.sound.rack;
    if (this.on || this.over || !r) return;
    var v = r.smith.get(this.spec[0], 0, r.ctx, r.now, true);
    if (!v) return;
    var src = r.ctx.createBufferSource(), g = r.gain(0), pan = r.pan(this.pan), t = r.ctx.currentTime;
    src.buffer = v.buf; src.loop = true; src.playbackRate.value = this.speed();
    src.connect(g); g.connect(pan); pan.connect(r.sfx);
    src.start(t, Math.random() * v.buf.duration * (r.now ? 0 : 1));
    this.on = { src: src, g: g, pan: pan };
    g.gain.setTargetAtTime(this.level(), t, 0.05);
  };
  Loop.prototype.level = function () { return this.vol * this.spec[1]; };
  Loop.prototype.speed = function () { return PK.clamp(this.spec[2] * Math.pow(2, this.pitch / 12), 0.05, 8); };
  /* {vol, pitch (semitones), pan}: whatever is given; heard within a frame
     or two and never as a click */
  Loop.prototype.set = function (o) {
    if (this.over) return this;
    o = o || {};
    this.vol = PK.clamp(num(o.vol, this.vol), 0, 3); this.pitch = num(o.pitch, this.pitch); this.pan = PK.clamp(num(o.pan, this.pan), -1, 1);
    if (!this.on) { this.begin(); return this; }
    var t = this.sound.rack.ctx.currentTime;
    this.on.g.gain.setTargetAtTime(this.level(), t, 0.04);
    this.on.src.playbackRate.setTargetAtTime(this.speed(), t, 0.05);
    if (this.on.pan.pan) this.on.pan.pan.setTargetAtTime(this.pan, t, 0.05);
    return this;
  };
  Loop.prototype.stop = function (sec) {
    if (this.over) return;
    this.over = true;
    var i = this.sound.loops.indexOf(this), n = this.on;
    if (i >= 0) this.sound.loops.splice(i, 1);
    this.on = null;
    if (!n) return;
    sec = PK.clamp(num(sec, 0.25), 0.01, 20);
    var t = this.sound.rack.ctx.currentTime;
    n.g.gain.cancelScheduledValues(t); n.g.gain.setTargetAtTime(0, t, sec / 3);
    n.src.onended = function () { try { n.src.disconnect(); n.g.disconnect(); n.pan.disconnect(); } catch (e) { /* gone */ } };
    try { n.src.stop(t + sec * 2); } catch (e) { /* never started */ }
  };

  // ------------------------------------------------- moments, in the music
  /* [who, how loud, [[beat, degree, beats long], ...]]; @lead, @pad and @bass
     are whoever has that job in the band just now, #name is a drum */
  var STINGS = {
    win: { beats: 5.5, major: 1, duck: 0.85, parts: [['@lead', 0.75, [[0, 3, 0.5], [0.5, 5, 0.5], [1, 8, 0.75], [1.75, 7, 0.25], [2, 8, 0.5], [2.5, 10, 0.5],
      [3, 12, 2]]], ['strings', 0.30, [[0, 1, 2], [0, 5, 2], [2, 4, 1], [2, 8, 1], [3, 3, 2.2], [3, 8, 2.2], [3, 12, 2.2]]],
      ['glock', 0.35, [[3, 12, 1], [3.25, 15, 1], [3.5, 17, 1], [3.75, 19, 1]]], ['@bass', 0.8, [[0, -6, 1], [1, -2, 1], [2, -3, 1], [3, -6, 2]]],
      ['#crash', 0.4, [[3]]], ['#tom', 0.6, [[2.5], [2.75]]], ['#kick', 0.8, [[0], [2], [3]]]] },
    lose: { beats: 5, major: 0, duck: 0.9, parts: [['@lead', 0.6, [[0, 5, 0.9], [1, 4, 0.45], [1.5, 3, 0.45], [2, 2, 0.45], [2.5, 1, 2]]],
      ['@pad', 0.4, [[0, 1, 1], [0, 3, 1], [1, 4, 1], [1, 6, 1], [2, 2, 0.5], [2, 5, 0.5], [2.5, 1, 2.2], [2.5, 3, 2.2]]],
      ['@bass', 0.75, [[0, -6, 1], [1, -3, 1], [2, -2, 0.5], [2.5, -6, 2]]]] },
    star: { beats: 2.5, major: 1, duck: 0.4, parts: [['glock', 0.5, [[0, 8, 1], [0.25, 10, 1], [0.5, 12, 1], [0.75, 15, 1], [1, 17, 1.5]]],
      ['strings', 0.25, [[1, 1, 1.2], [1, 5, 1.2], [1, 10, 1.2]]]] },
    reveal: { beats: 5, major: 1, duck: 0.7, parts: [['harp', 0.5, [[0, 1, 1], [0.2, 2, 1], [0.4, 3, 1], [0.6, 5, 1], [0.8, 6, 1], [1, 8, 1], [1.2, 9, 1], [1.4, 10, 1],
      [1.6, 12, 1], [1.8, 13, 1], [2, 15, 1]]], ['strings', 0.34, [[0, 4, 2], [0, 5, 2], [0, 9, 2], [2, 3, 2.6], [2, 5, 2.6], [2, 8, 2.6], [2, 10, 2.6]]],
      ['@bass', 0.8, [[0, -2, 2], [2, -6, 2.6]]], ['#crash', 0.35, [[2]]], ['glock', 0.3, [[2, 17, 1], [2.25, 19, 1], [2.5, 22, 1]]]] },
    start: { beats: 2, major: 1, duck: 0.3, parts: [['@lead', 0.6, [[0, 5, 0.25], [0.25, 5, 0.25], [0.5, 8, 0.5], [1, 10, 0.8]]], ['#snare', 0.6, [[0], [0.25], [0.5]]],
      ['#crash', 0.3, [[1]]]] },
    tada: { beats: 3, major: 1, duck: 0.6, parts: [['brass', 0.5, [[0, 5, 0.35], [0, 7, 0.35], [0, 9, 0.35], [0.5, 3, 1.8], [0.5, 5, 1.8], [0.5, 8, 1.8]]],
      ['@bass', 0.8, [[0, -2, 0.4], [0.5, -6, 1.8]]], ['#crash', 0.45, [[0.5]]], ['#kick', 0.9, [[0], [0.5]]]] },
    danger: { beats: 4, major: 0, duck: 0.5, parts: [['cello', 0.45, [[0, 1, 0.45], [0.5, 'b2', 0.45], [1, 1, 0.45], [1.5, 'b5', 2]]],
      ['bone', 0.34, [[1.5, 'b5,', 2], [1.5, '1,', 2]]], ['#taiko', 0.8, [[0], [1], [1.5]]]] }
  };

  /* =================================================================== 9
     PK.Sound: the clock, the timer that keeps the band fed, and everything
     the games call. */
  var AHEAD = 0.42, BEHIND = 0.03;                              // how far in advance notes are laid down (sec)
  function perf() { return (global.performance && performance.now ? performance.now() : Date.now()) / 1000; }

  /* o: lite (a slow phone: fewer voices, the smallest room, a lower rate),
     latency ('interactive', 'balanced', 'playback' or seconds) */
  function Sound(o) {
    o = o || {};
    this.lite_ = !!o.lite; this.hint = o.latency || 'interactive';
    this.ctx = null; this.rack = null; this.smith = new Smith(o.lite ? 22e6 : 0);
    this.deck = null; this.old = []; this.loops = []; this.song = null;
    this.vol = { music: 1, sfx: 1 }; this.goal = 1; this.muffle = 0;
    this.held = false; this.paused_ = false; this.hidden = false; this.dead = false;
    this.c_ = 0; this.ep = perf(); this.ea = 0; this.base = 0; this.mode = 0; this.seen = [0, this.ep];
    this.lat = 0.03; this.pace = 0.5; this.off = 0;             // seconds a beat, and what the beat stood at, once the music stops
    this.beats = []; this.bars = []; this.ends = []; this.beatAt = -1; this.barAt = -1; this.spent = [];
    this.waiting = null; this.wake = 0;
    this.listen(o.window || (typeof window !== 'undefined' ? window : null));
  }

  // ---------------------------------------------------------- waking up
  /* Phones let nothing sound until a finger has lifted.  unlock() may be
     called from any touch; the listeners here do it anyway, and again after
     a phone call has taken the sound away. */
  Sound.prototype.listen = function (w) {
    var self = this;
    if (!w || !w.addEventListener) return;
    this.w = w;
    this.h = {
      touch: function () { self.unlock(); },
      see: function () { self.look(!!(w.document && w.document.hidden)); },
      away: function () { self.look(true); },
      back: function () { self.look(!!(w.document && w.document.hidden)); }
    };
    ['pointerup', 'touchend', 'click', 'keydown'].forEach(function (n) { w.addEventListener(n, self.h.touch, true); });
    if (w.document) w.document.addEventListener('visibilitychange', this.h.see);
    w.addEventListener('pagehide', this.h.away); w.addEventListener('pageshow', this.h.back);
  };
  Sound.prototype.unlock = function () {
    if (this.dead) return false;
    if (!this.ctx) this.boot();
    var c = this.ctx;
    if (!c) return false;
    if (this.stuck && !this.held && !this.hidden) { this.rebuild(); c = this.ctx; if (!c) return false; }
    if (c.state !== 'running' && !this.held && !this.hidden) {
      this.asked = perf();
      try {
        var p = c.resume();
        if (p && p['catch']) p['catch'](function () { /* the next touch will do */ });
        // iOS wants to hear something start inside the touch itself
        var s = c.createBufferSource();
        s.buffer = c.createBuffer(1, 1, 22050); s.connect(c.destination); s.start(0);
      } catch (e) { /* the next touch will do */ }
    }
    this.tick();
    return c.state === 'running';
  };
  Sound.prototype.boot = function () {
    var C = global.AudioContext || global.webkitAudioContext, c = null;
    if (!C) { this.dead = !!global.document; return; }
    var ask = { latencyHint: this.hint };
    if (this.lite_) ask.sampleRate = 32000;
    try { c = new C(ask); } catch (e) { try { c = new C(); } catch (e2) { this.dead = true; return; } }
    try { this.rack = new Rack(c, this.smith, false); } catch (e3) { this.dead = true; try { c.close(); } catch (e4) { /* fine */ } return; }
    this.ctx = c;
    var self = this;
    c.onstatechange = function () {
      if (c !== self.ctx) return;
      self.tick();
      if (c.state === 'running' && self.early) {
        var l = self.early; self.early = null;
        if (perf() - self.asked < 0.6) l.forEach(function (e) { self.play(e[0], e[1]); });
      }
    };
    this.stuck = false; this.seen = [c.currentTime, perf()];
    this.lite(this.lite_);
    this.levels(true);
    if (this.song) this.rack.shift = this.keyShift();
    this.warm();
    this.loops.forEach(function (l) { l.on = null; l.begin(); });
  };
  /* spare a slow phone: may be switched while playing */
  Sound.prototype.lite = function (on) {
    this.lite_ = on = on !== false;
    if (!this.rack) return;
    this.rack.cap.music = on ? 26 : 44; this.rack.cap.sfx = on ? 18 : 30;
    this.rack.small = on;
    this.rack.space(this.deck && !this.deck.ghost ? this.deck.song.room : 'room');
  };
  /* a context that says it is running and is not (it happens after calls on
     some phones) is left behind for a new one */
  Sound.prototype.rebuild = function () {
    var was = this.ctx, d = this.deck;
    this.clock();
    this.ctx = null; this.rack = null; this.mode = 0; this.ep = perf(); this.old = [];
    if (d) { this.deck = null; this.waiting = { song: d.song, t0: d.t0, at: -1, i: d.i, lap: d.lap, k: d.k }; }
    try { was.close(); } catch (e) { /* it is no use anyway */ }
    this.boot();
  };
  /* What an effect will need, found out by playing it to a stand-in that only
     takes notes. */
  function needs(name, shift) {
    var out = [], me = Object.create(Shot.prototype), f = FX[name];
    if (!f) return out;
    me.step = 0; me.semis = 0; me.k = 1; me.slow = 1; me.vol = 1; me.shift = f.o.tuned ? shift : 0;
    me.tone = me.noise = me.fm = function () { return me; };
    me.hit = function (n) { n = own(ALIAS, n) || n; var V = foundry().V[n]; if (V && V.shot) for (var z = 0; z < V.n; z++) out.push([n, z]); return me; };
    me.note = function (i, m) { var V = foundry().V[i]; if (V && !V.shot) out.push([i, zoneOf(V, m + me.shift)]); return me; };
    try { f.make(me, {}); } catch (e) { /* it reads something only a real one has */ }
    return out;
  }
  /* the sounds everything uses, made while nobody is waiting for them; then,
     when the first rush is over, those of every effect there is */
  Sound.prototype.warm = function () {
    var r = this.rack, self = this;
    setTimeout(function () {
      if (self.rack !== r || self.lite_ || self.smith.how !== 'worker') return;       // (never on the page's own time)
      Object.keys(FX).forEach(function (n) { needs(n, r.shift).forEach(function (v) { self.smith.ask(v[0], v[1], r.ctx.sampleRate); }); });
    }, 2500);
    ['click', 'block_hi', 'stick', 'stomp', 'kick_soft', 'wet', 'plank', 'rubble', 'tin', 'crash'].forEach(function (n) {
      for (var z = 0; z < foundry().V[n].n; z++) self.smith.ask(n, z, r.ctx.sampleRate);
    });
    [['marimba', 72], ['marimba', 79], ['marimba', 84], ['glock', 84], ['glock', 91], ['glock', 96], ['kalimba', 72], ['celesta', 84],
      ['harp', 72]].forEach(function (p) {
      self.smith.ask(p[0], zoneOf(foundry().V[p[0]], p[1] + r.shift), r.ctx.sampleRate);
    });
    r.hiss();
  };
  Sound.prototype.look = function (hidden) {
    if (hidden === this.hidden) return;
    this.clock();
    this.hidden = hidden;
    this.ep = perf();
    if (!this.ctx) return;
    try { var p = hidden ? this.ctx.suspend() : (this.held ? null : this.ctx.resume()); if (p && p['catch']) p['catch'](function () { /* fine */ }); } catch (e) {
      /* fine */ }
    if (!hidden) this.wake = this.ep;
  };
  Sound.prototype.suspend = function () {
    if (this.held) return;
    this.clock();
    this.held = true;
    if (this.ctx) try { var p = this.ctx.suspend(); if (p && p['catch']) p['catch'](function () { /* fine */ }); } catch (e) { /* fine */ }
  };
  Sound.prototype.resume = function () {
    if (!this.held) return;
    this.held = false; this.ep = this.wake = perf();
    if (this.ctx && !this.hidden) try { var p = this.ctx.resume(); if (p && p['catch']) p['catch'](function () { /* the next touch will do */ }); } catch (e) {
      /* fine */ }
  };

  // ------------------------------------------------------------ the clock
  /* is the audio clock really going? */
  Sound.prototype.live = function () { return !!this.ctx && !this.stuck && this.ctx.state === 'running' && !this.held && !this.hidden; };
  /* Seconds, never backwards.  With sound running it follows the audio
     clock, whose steps (a buffer at a time) are smoothed with the page's own;
     otherwise it simply goes on, so a muted game still dances. */
  Sound.prototype.clock = function () {
    var p = perf();
    if (this.held || this.hidden) { this.ep = p; return this.c_; }
    if (this.wake) {
      // coming back from a pause: wait for the sound itself, so the two set off together
      if (this.ctx && this.mode === 1 && this.ctx.state !== 'running' && p - this.wake < 0.7) { this.ep = p; return this.c_; }
      if (this.mode === 1 && this.live()) { this.ea = this.ctx.currentTime; this.ep = p; }
      this.wake = 0;
    }
    if (this.live()) {
      var a = this.ctx.currentTime, e, d;
      if (this.mode !== 1) { this.mode = 1; this.base = this.c_ + Math.max(0, p - this.ep) - a; e = a; }
      else {
        var dt = p - this.ep;
        e = this.ea + dt; d = a - e;
        // it moves a buffer at a time, 3 to 40 ms: keep to the front edge of the
        // steps, drawn up to it quickly and let back slowly
        e = d > 0.25 || d < -0.25 ? a : e + d * (1 - Math.exp(-dt * (d > 0.06 ? 60 : (d > 0 ? 6.5 : 1.1))));
      }
      this.ea = e; this.ep = p;
      if (e + this.base > this.c_) this.c_ = e + this.base;
    } else {
      this.mode = 0;
      this.c_ += Math.max(0, Math.min(1, p - this.ep)); this.ep = p;
    }
    return this.c_;
  };
  Sound.prototype.along = function () { return this.deck ? (this.paused_ ? this.pausedAt : this.clock()) - this.deck.t0 : 0; };
  /* seconds into the song; below zero while it is still counting in, or its
     instruments are still being made */
  Sound.prototype.songTime = function () {
    var w = this.waiting;
    return w && !w.bar && w.at !== -1 ? -Math.max(0.05, w.lead || 0) : this.along();
  };
  Object.defineProperty(Sound.prototype, 'latency', { get: function () { return this.live() ? this.lat : 0; } });
  Object.defineProperty(Sound.prototype, 'bpm', { get: function () { return 60 / this.beatLength; } });
  Object.defineProperty(Sound.prototype, 'beatLength', { get: function () {
    return this.deck ? this.deck.song.beat : (this.waiting ? this.waiting.song.beat : this.pace);
  } });
  /* the beat the ear is hearing now: 0 as the song starts, 1 a beat later */
  Object.defineProperty(Sound.prototype, 'beat', { get: function () {
    if (this.waiting && !this.deck) return 0;
    if (!this.deck) return Math.max(0, (this.clock() - this.off) / this.pace);
    var d = this.deck, b = (this.along() - this.latency) / d.song.beat;
    // the latency is only an estimate and may grow: wait for it, do not step back
    if (d.shown !== undefined && b < d.shown && d.shown - b < 0.3) b = d.shown;
    d.shown = b;
    return b < 0 && !d.lead ? 0 : b;
  } });
  /* where in the song that is: {bar, beat (in the bar), section, chord} */
  Sound.prototype.where = function () {
    var d = this.deck;
    if (!d) return { bar: 0, beat: this.beat % 4, section: '', chord: null };
    var s = d.song, t = this.along() - this.latency;
    if (!s.once && t >= s.len) t = s.loopAt + (t - s.loopAt) % Math.max(0.01, s.len - s.loopAt);
    var i = PK.clamp(Math.floor(t / (s.beat * s.beats) + 1e-6), 0, Math.max(0, s.bars.length - 1)), b = s.bars[i];
    return { bar: i, beat: PK.mod(t / s.beat, s.beats), section: b ? b.section : '', chord: b ? b.chord.s : null };
  };
  function onList(list, fn) { list.push(fn); return function () { var i = list.indexOf(fn); if (i >= 0) list.splice(i, 1); }; }
  /* fn(beat) on every beat as it is heard; -> call the result to stop */
  Sound.prototype.onBeat = function (fn) { this.beatAt = Math.floor(this.beat); var off = onList(this.beats, fn); this.follow(); return off; };
  Sound.prototype.onBar = function (fn) { this.barAt = Math.floor(this.beat / this.perBar()); var off = onList(this.bars, fn); this.follow(); return off; };
  /* fn(song) when a song that is played once has finished */
  Sound.prototype.onEnd = function (fn) { return onList(this.ends, fn); };
  Sound.prototype.perBar = function () { return this.deck ? this.deck.song.beats : 4; };
  Sound.prototype.follow = function () {
    var self = this, raf = global.requestAnimationFrame;
    if (this.chasing || !(this.beats.length + this.bars.length)) return;
    this.chasing = true;
    function step() { self.chasing = false; self.update(); self.follow(); }
    if (raf) raf.call(global, step); else setTimeout(step, 16);
  };
  /* calls whoever is due.  It runs by itself; a game that calls it at the
     top of its own frame hears of a beat in the very frame it falls */
  Sound.prototype.update = function () {
    if (!(this.beats.length + this.bars.length)) return;
    var b = Math.floor(this.beat + 1e-6), n = Math.floor(b / this.perBar()), i, l;
    if (b < this.beatAt) { this.beatAt = b - 1; this.barAt = n - 1; }        // a new song
    if (b > this.beatAt) { this.beatAt = b; l = this.beats.slice(); for (i = 0; i < l.length; i++) call(l[i], b); }
    if (n > this.barAt && b >= 0) { this.barAt = n; l = this.bars.slice(); for (i = 0; i < l.length; i++) call(l[i], n); }
  };
  function call(fn, a) { try { fn(a); } catch (e) { grumble(e); } }
  var grumbled = 0;
  function grumble(e) { if (grumbled++ < 5 && global.console) console.warn('PK.sound:', e && e.message || e); }

  // ------------------------------------------------------------ the music
  var known = {}, knownList = [];
  /* a song as it is; or a spec or a band's name, composed (once) */
  function songOf(song) {
    if (!song) return null;
    if (typeof song === 'object' && song.sections) return song;
    var key;
    try { key = JSON.stringify(typeof song === 'string' ? { style: song } : song); } catch (e) { key = 'x'; }
    if (!known[key]) { known[key] = PK.compose(song); knownList.push(key); if (knownList.length > 12) delete known[knownList.shift()]; }
    return known[key];
  }
  /* A song (however it was written), a compose() spec, a band's name, or null
     for silence.  o: fade (sec), lead (sec of count-in before beat 0),
     restart (even if it is the one playing), at ('bar' waits for the end of
     this one's bar) */
  Sound.prototype.music = function (song, o) {
    o = o || {};
    var fade = within(o.fade, 0.6, 0, 20), d = this.deck, s, self = this;
    song = songOf(song);
    if (!song) {
      if (d) { this.pace = d.song.beat; this.off = this.clock() - Math.max(0, this.along()); this.retire(d, fade); }
      this.deck = null; this.waiting = null; this.song = null; this.paused_ = false;
      return null;
    }
    if (d && d.song.song === song && !o.restart) return this.song;
    s = compile(song);
    this.waiting = { song: s, fade: fade, lead: within(o.lead, 0, 0, 30), since: perf(), bar: o.at === 'bar' && !!d };
    this.song = {
      name: song.name || '', data: song, bpm: s.bpm, key: song.key || 'C', scale: s.scale.name, length: s.len, loopAt: s.loopAt, beats: s.beats,
      events: function (part) { return PK.songEvents(song, part); }
    };
    this.paused_ = false;
    if (this.rack) this.rack.shift = this.keyShift();
    // to the front of the queue, the first ones needed foremost
    this.need(s).reverse().forEach(function (v) { self.smith.ask(v[0], v[1], self.ctx ? self.ctx.sampleRate : 0, true); });
    this.tick();
    return this.song;
  };
  /* the voices a song uses, soonest first; ``first``: only what its opening needs */
  Sound.prototype.need = function (s, first) {
    var seen = {}, out = [], V = foundry().V, from = s.ev.length ? s.ev[0].t : 0;
    s.ev.forEach(function (e) {
      var v = V[e.i], z;
      if (!v || (first && e.t > from + first)) return;
      if (e.n === null) { for (z = 0; z < (first ? 1 : v.n); z++) if (!seen[e.i + z]) { seen[e.i + z] = 1; out.push([e.i, z]); } return; }
      z = zoneOf(v, e.n);
      if (!seen[e.i + z]) { seen[e.i + z] = 1; out.push([e.i, z]); }
    });
    if (bedOf(s.song)) out.push([bedOf(s.song), 0]);
    return out;
  };
  /* have a song's instruments made before they are wanted, so music() starts
     at once: sound.prepare(song, function () {...}); or a list of effects:
     sound.prepare(['explode', 'cheer']) */
  Sound.prototype.prepare = function (song, done) {
    var l = [], self = this, t0 = perf(), shift = this.rack ? this.rack.shift : 0;
    if (Array.isArray(song)) song.forEach(function (n) { l = l.concat(needs(n, shift)); });
    else { song = songOf(song); if (!song) return null; l = this.need(compile(song)); }
    l.forEach(function (v) { self.smith.ask(v[0], v[1], self.ctx ? self.ctx.sampleRate : 0); });
    (function look() {
      var left = l.filter(function (v) { return !self.smith.ready(v[0], v[1]); }).length;
      if (left && perf() - t0 < 12) setTimeout(look, 60); else if (done) call(done, left);
    })();
    return song;
  };
  /* the waiting song goes on as soon as its first bars can be played */
  Sound.prototype.begin = function () {
    var w = this.waiting, d = this.deck, self = this, now = this.clock(), rack = this.rack, resume = w.at === -1;
    if (!resume && this.live() && this.vol.music > 0 && perf() - w.since < 1.6) {
      if (this.need(w.song, 3).some(function (v) { return !self.smith.ready(v[0], v[1]); })) return;
    }
    if (!rack && this.ctx) return;
    var at = resume ? w.t0 : now + (this.live() ? 0.09 : 0.001) + w.lead;
    if (w.bar && d) {
      var bar = d.song.beat * d.song.beats, left = bar - PK.mod(now - d.t0, bar);
      at = now + (left < 0.12 ? left + bar : left);
      if (this.live() && !d.ghost) d.pump(at - d.t0, now - d.t0 - BEHIND, false, this.goal);       // the old band sees its bar out
    }
    this.waiting = null;
    if (d) this.retire(d, w.fade, w.bar ? at - now : 0);
    this.deck = rack ? new Deck(rack, w.song, at, this.base) : new Ghost(w.song, at);
    this.deck.lead = w.lead || 0;
    if (resume) { this.deck.i = w.i; this.deck.lap = w.lap; this.deck.k = w.k; } else {
      this.deck.k = this.goal; this.beatAt = Math.min(this.beatAt, -1); this.barAt = -1;
    }
    if (rack) { rack.space(w.song.room); rack.shift = this.keyShift(); }
  };
  /* a deck with nobody listening: it only turns the pages */
  function Ghost(song, at) { this.song = song; this.t0 = at; this.i = 0; this.lap = 0; this.k = 1; this.bar = -1; this.ghost = true; this.late = 0; }
  Ghost.prototype.pump = Deck.prototype.pump; Ghost.prototype.latch = function (bar, goal) { this.bar = bar; if (goal !== undefined) this.k = goal; };
  Ghost.prototype.fire = Ghost.prototype.fade = Ghost.prototype.free = Ghost.prototype.join = function () { /* silence */ };

  Sound.prototype.retire = function (d, sec, wait) {
    if (d.ghost) return;
    var self = this;
    if (wait > 0.02) setTimeout(function () { d.fade(Math.max(0.05, sec)); }, wait * 1000); else d.fade(Math.max(0.03, sec));
    this.old.push(d);
    setTimeout(function () { d.free(); self.old = self.old.filter(function (x) { return x !== d; }); }, (Math.max(0, wait || 0) + sec * 1.6 + 0.9) * 1000);
  };
  /* C to the key of the song, by the shorter way.  Effects climb a major
     five-note ladder, which fits a minor key from its third */
  Sound.prototype.keyShift = function () {
    var s = this.waiting ? this.waiting.song : (this.deck ? this.deck.song : null);
    if (!s) return 0;
    var k = PK.mod(s.key + (s.scale.notes[2] === 3 ? 3 : 0), 12);
    return k > 6 ? k - 12 : k;
  };

  /* Sixteen times a second, whatever the frame rate is doing.  The notes are
     laid down so far ahead that the page may freeze for a third of a second
     and the band plays on. */
  Sound.prototype.tick = function () {
    if (this.free_) return;
    var self = this, c = this.ctx, p = perf(), now = this.clock(), d;
    if (!this.timer) this.timer = setInterval(function () { self.tick(); }, 60);
    if (c && c.state === 'running' && !this.held && !this.hidden) {
      if (c.currentTime !== this.seen[0]) { this.seen = [c.currentTime, p]; this.stuck = false; }
      else if (p - this.seen[1] > 0.9) this.stuck = true;
      var o = num(c.outputLatency, 0), l = PK.clamp(num(c.baseLatency, 0.01) + (o > 0 ? o : 0.02) + 0.006, 0, 0.5);       // + the glue's own look-ahead
      this.lat += (l - this.lat) * 0.06;
    } else this.seen[1] = p;
    if (this.rack && (this.turns = (this.turns || 0) + 1) % 8 === 0) {
      this.rack.crowd(this.rack.voices.music, c.currentTime, 1e9); this.rack.crowd(this.rack.voices.sfx, c.currentTime, 1e9); this.sweep(c.currentTime);
    }
    if (this.rack && this.rack.wantRoom) this.rack.space(this.rack.wantRoom);
    if (this.waiting && !this.held && !this.hidden && !this.paused_) this.begin();
    d = this.deck;
    if (d && d.ghost && this.rack) {
      this.waiting = { song: d.song, t0: d.t0, at: -1, i: d.i, lap: d.lap, k: d.k, fade: 0 }; this.deck = null; this.begin(); d = this.deck;
    }
    if (this.rack) for (var i = 0; i < this.loops.length; i++) if (!this.loops[i].on) this.loops[i].begin();
    if (!d || this.held || this.hidden || this.paused_) return;
    var live = this.live() && !d.ghost, heard = live && this.vol.music > 0, t = now - d.t0;
    if (heard) {
      d.base = this.base;
      if (!d.heard) { d.heard = true; if (t > 0.3) { d.pump(t + 0.05, t + 0.05, true, this.goal); d.join(t); } }
      d.pump(t + AHEAD, t - BEHIND, false, this.goal);
    } else { d.heard = false; d.pump(t, t, true, this.goal); }
    if (d.song.once && t > d.song.len + 0.4 && !d.over) { d.over = true; this.ends.slice().forEach(function (f) { call(f, d.song.song); }); }
  };

  /* 0..1: how much of the band is playing.  Heard at the next bar. */
  Sound.prototype.intensity = function (k) {
    if (k === undefined) return this.goal;
    this.goal = within(k, this.goal, 0, 1);
    return this.goal;
  };
  /* hold the song (and the beat with it) while effects go on: a pause menu */
  Sound.prototype.pause = function (on) {
    on = on !== false;
    if (on === this.paused_) return;
    if (!this.deck) { this.paused_ = on; this.tick(); return; }                              // before it has begun: then it does not begin yet
    if (on) {
      this.pausedAt = this.clock(); this.paused_ = true;
      if (this.rack && !this.deck.ghost) {
        this.deck.fade(0.05, 0);
        var r = this.rack, t = this.ctx.currentTime; r.voices.music.forEach(function (v) { r.hush(v, t, 0.04); }); r.voices.music.length = 0;
      }
      this.rest_ = this.along();
    } else {
      var d = this.deck, back = this.rest_;
      this.paused_ = false;
      d.t0 = this.clock() - back;
      // find the place again
      var u = back; d.lap = 0;
      if (!d.song.once) while (u >= d.song.len && d.song.len > d.song.loopAt) { u -= d.song.len - d.song.loopAt; d.lap += d.song.len - d.song.loopAt; }
      for (d.i = 0; d.i < d.song.ev.length && d.song.ev[d.i].t < u; d.i++);
      if (!d.ghost && this.rack) d.fade(0.03, 1);
      if (this.live() && this.vol.music > 0 && !d.ghost) { d.base = this.base; d.join(back); }
      this.tick();
    }
  };
  /* One part louder or softer, 0..1.5, over sec: a rhythm game takes the tune
     away while the player misses it: sound.part('lead', 0, 0.05) */
  Sound.prototype.part = function (name, vol, sec) {
    var d = this.deck, t;
    if (!d || d.ghost || !this.ctx) return;
    t = this.ctx.currentTime;
    (name === 'drums' ? ['drums', 'drums-', 'drums+'] : [name]).forEach(function (p) {
      var g = d.parts[p], o = d.song.parts[p] || ROLES.drums;
      if (g) glide(g.gain, o.vol * d.song.gain * within(vol, 1, 0, 1.5), t, within(sec, 0.08, 0.005, 10));
    });
  };
  /* pull the music back by ``amount`` (0..1) and let it return over sec */
  Sound.prototype.duck = function (amount, sec) {
    if (!this.rack || !this.live()) return;
    var t = this.ctx.currentTime, to = 1 - within(amount, 0.5, 0, 1) * 0.92, back = within(sec, 0.5, 0.02, 20);
    if (this.duckEnd > t && this.duckTo < to) { to = this.duckTo; back = Math.max(back, this.duckEnd - t); }        // a small one never cuts a big one short
    this.duckTo = to; this.duckEnd = t + back;
    [this.rack.music, this.rack.wet].forEach(function (s) {
      s.duck.gain.cancelScheduledValues(t); s.duck.gain.setTargetAtTime(to, t, 0.016); s.duck.gain.setTargetAtTime(1, t + back * 0.45, back * 0.2);
    });
  };
  /* 0 clear .. 1 under water, or behind a door */
  Sound.prototype.lowpass = function (k) {
    this.muffle = within(k, 0, 0, 1);
    if (!this.rack) return;
    var r = this.rack, f = this.ctx.sampleRate * 0.49 * Math.pow(320 / (this.ctx.sampleRate * 0.49), this.muffle), t = this.ctx.currentTime;
    r.music.low.frequency.setTargetAtTime(f, t, 0.09); r.wet.low.frequency.setTargetAtTime(f, t, 0.09);
  };
  Sound.prototype.setMusic = function (v) { this.vol.music = within(v, 1, 0, 1); this.levels(); };
  Sound.prototype.setSfx = function (v) { this.vol.sfx = within(v, 1, 0, 1); this.levels(); };
  Sound.prototype.levels = function (now) {
    var r = this.rack;
    if (!r) return;
    var m = Math.pow(this.vol.music, 1.6), s = Math.pow(this.vol.sfx, 1.6), t = this.ctx.currentTime;
    function put(p, v) { if (now) p.value = v; else p.setTargetAtTime(v, t, 0.03); }
    put(r.music.vol.gain, m); put(r.wet.vol.gain, m); put(r.sfx.gain, s); put(r.sfxWet.gain, s);
    if (this.muffle) this.lowpass(this.muffle);
  };

  // ---------------------------------------------------------- the effects
  /* sound.play('coin', {step: 4}).  Unknown names, no sound yet, too many at
     once: it quietly does nothing.  -> something with .stop(sec), or null */
  Sound.prototype.play = function (name, o) {
    var f = FX[name], r = this.rack;
    if (!f || !r || this.vol.sfx <= 0) return null;
    if (!this.live()) {
      // the very tap that wakes the sound is owed its click
      if (this.asked && perf() - this.asked < 0.5 && !this.held && !this.hidden && (!this.early || this.early.length < 3)) (this.early = this.early ||
        []).push([name, o]);
      return null;
    }
    o = o && typeof o === 'object' ? o : {};
    var d = f.o, at = this.ctx.currentTime + 0.004 + within(o.delay, 0, 0, 60), l = r.recent[name] || (r.recent[name] = []), gap = d.gap || 0.018, i;
    // twenty coins in one frame are one coin
    for (i = l.length - 1; i >= 0; i--) { if (l[i].end < at - 0.02) l.splice(i, 1); else if (Math.abs(l[i].at0 - at) < gap) return null; }
    while (l.length >= (d.max || 6)) l.shift().stop(0.04);
    var s = new Shot(r, name, at, o, d);
    l.push(s);
    this.spent.push(s);
    try { f.make(s, o); } catch (e) { grumble(e); }
    if (d.duck && !o.delay) this.duck(d.duck[0] * Math.min(1, num(o.vol, 1)), d.duck[1]);
    this.sweep(at);
    return s;
  };
  /* shots that are over let go of their last nodes */
  Sound.prototype.sweep = function (at) {
    var l = this.spent, k = 0;
    for (var i = 0; i < l.length; i++) if (l[i].end + 0.4 < at) {
      try { l[i].out.disconnect(); if (l[i].last !== l[i].out) l[i].last.disconnect(); } catch (e) { /* gone */ }
    } else l[k++] = l[i];
    l.length = k;
  };
  /* a world's own effect.  o: tuned, own, wet, duck, gap, max, as above */
  Sound.prototype.register = function (name, make, o) {
    if (typeof make !== 'function') return this;
    FX[name] = { make: make, o: o || {} };
    var r = this.rack, self = this;
    if (r && this.smith.how === 'worker') needs(name, r.shift).forEach(function (v) { self.smith.ask(v[0], v[1], r.ctx.sampleRate); });
    return this;
  };
  Sound.prototype.has = function (name) { return !!FX[name]; };
  Sound.prototype.loop = function (name, o) { return new Loop(this, name, o); };
  Sound.prototype.stopLoops = function (sec) { this.loops.slice().forEach(function (l) { l.stop(sec); }); };

  /* A short flourish in the music's own key and time, on the next half beat. */
  Sound.prototype.stinger = function (name, o) {
    var S = own(STINGS, name), r = this.rack, d = this.deck;
    if (!S) return this.play(name, o);
    if (!r || !this.live() || this.vol.sfx <= 0) return null;
    o = o || {};
    var beat = this.beatLength, now = this.clock(), at = this.ctx.currentTime + 0.02, song = d && !d.ghost ? d.song : null, key = song ? song.key : 0;
    while (beat > 0.62) beat /= 2;
    while (beat < 0.31) beat *= 2;
    if (song && !this.paused_) { var h = song.beat / 2, wait = h - PK.mod(now - d.t0, h); if (wait < 0.24) at = this.ctx.currentTime + wait; }
    var shot = new Shot(r, name, at, { vol: num(o.vol, 1), wet: 0.4 }, {}), scale = SCALES[S.major || (song && song.scale.notes[2] === 4) ? 'major' : 'minor'],
      tonic = 60 + key - (key > 6 ? 12 : 0), band = song ? song.parts : {};
    S.parts.forEach(function (p) {
      var who = p[0], drum = who[0] === '#', low = who === '@bass', kit = song && song.song.kit || {};
      if (drum) {
        who = kit[who.slice(1)] || who.slice(1); p[2].forEach(function (n) { shot.hit(who, { at: n[0] * beat, vol: p[1] * (DRUMS[who] || 0.6) * 1.2, wob: 0.01 }); });
        return;
      }
      if (who[0] === '@') who = band[who.slice(1)] ? band[who.slice(1)].i : { '@lead': 'trumpet', '@pad': 'strings', '@bass': 'finger' }[who];
      var home = low ? 40 : (HOME[who] || 72), sum = 0;
      p[2].forEach(function (n) { sum += tonic + degree(n[1], scale); });
      var move = 12 * Math.round((home - sum / p[2].length) / 12);
      p[2].forEach(function (n) { shot.note(who, tonic + degree(n[1], scale) + move, { at: n[0] * beat, dur: n[2] * beat * 0.95, vol: p[1] }); });
    });
    this.spent.push(shot);
    this.duck(S.duck, S.beats * beat);
    return shot;
  };

  /* everything at rest between runs: loops and effects stop, the music may stay */
  Sound.prototype.reset = function (sec) {
    this.stopLoops(sec);
    this.spent.slice().forEach(function (s) { s.stop(0.05); });
    this.goal = 1; this.lowpass(0);
    this.beats = []; this.bars = []; this.ends = [];
  };
  Sound.prototype.stats = function () {
    var r = this.rack, v = r ? r.voices : { music: [], sfx: [] };
    return { music: v.music.length, sfx: v.sfx.length, loops: this.loops.length, shots: this.spent.length, decks: this.old.length + (this.deck ? 1 : 0),
      late: this.deck ? this.deck.late : 0, played: r ? r.count.played : 0, stolen: r ? r.count.stolen : 0, missed: r ? r.count.missed : 0,
      nodes: r ? r.count.nodes : 0,
             voices: this.smith.made, megabytes: +(this.smith.bytes / 1e6).toFixed(1), waiting: this.smith.queue.length, maker: this.smith.how,
               state: this.ctx ? this.ctx.state : 'none', stuck: !!this.stuck };
  };
  Sound.prototype.free = function () {
    var w = this.w, h = this.h;
    this.free_ = true;
    clearInterval(this.timer); this.timer = null;
    if (w && h) {
      ['pointerup', 'touchend', 'click', 'keydown'].forEach(function (n) { w.removeEventListener(n, h.touch, true); });
      if (w.document) w.document.removeEventListener('visibilitychange', h.see);
      w.removeEventListener('pagehide', h.away); w.removeEventListener('pageshow', h.back);
    }
    this.stopLoops(0.01); this.beats = []; this.bars = []; this.dead = true;
    if (this.smith.worker) try { this.smith.worker.terminate(); } catch (e) { /* gone */ }
    if (this.ctx) try { this.ctx.close(); } catch (e2) { /* gone */ }
    this.ctx = this.rack = this.deck = null;
  };

  /* The same rack and the same players, into a buffer instead of the
     speaker: how tools/pocket/soundcheck.js listens.
       {song | effect | loop | stinger, options, seconds, intensity, rate}
     -> a promise of {buffer, count, ms (setting it up)} */
  Sound.offline = function (o) {
    var rate = o.rate || 44100, s = o.song ? compile(o.song.sections ? o.song : PK.compose(o.song)) : null, sec = o.seconds || (s ? s.len + 2 : 4),
      C = global.OfflineAudioContext || global.webkitOfflineAudioContext;
    var ctx = new C(2, Math.ceil(sec * rate), rate), smith = Sound.offline.smith || (Sound.offline.smith = new Smith()), t0 = perf(), rack = new Rack(ctx, smith, true),
      fake, d;
    if (s) rack.space(s.room);
    fake = Object.create(Sound.prototype);
    fake.ctx = ctx; fake.rack = rack; fake.vol = { music: 1, sfx: 1 }; fake.loops = []; fake.spent = []; fake.pace = 0.5; fake.off = 0; fake.smith = smith;
    fake.live = function () { return true; }; fake.clock = function () { return 0; };
    if (o.key !== undefined) rack.shift = o.key;
    if (s) {
      d = new Deck(rack, s, 0, 0);
      d.k = within(o.intensity, 1, 0, 1);
      if (o.parts) Object.keys(d.parts).forEach(function (p) { if (o.parts.indexOf(p) < 0) d.parts[p].gain.value = 0; });
      if (o.dry) d.wet.gain.value = 0;
      fake.deck = d;
      if (ctx.suspend && o.live !== false) {
        // a quarter of a second at a time, as it is done live: a song's thousand notes are never all there at once
        d.pump(AHEAD, 0, false, d.k);
        for (var q = 0.25; q < sec; q += 0.25) feed(q);
      } else d.pump(sec, 0, false, d.k);
    }
    function feed(q) {
      ctx.suspend(q).then(function () {
        if (o.follow) o.follow(q, d);
        d.pump(q + AHEAD, q - BEHIND, false, d.goal === undefined ? d.k : d.goal);
        ctx.resume();
      });
    }
    if (o.effect) {
      if (Array.isArray(o.effect)) o.effect.forEach(function (e) { rack.recent = {}; Sound.prototype.play.call(fake, e[0], e[1]); });
      else Sound.prototype.play.call(fake, o.effect, o.options);
    }
    if (o.stinger) Sound.prototype.stinger.call(fake, o.stinger, o.options);
    if (o.loop) fake.loop(o.loop, o.options);
    var ms = (perf() - t0) * 1000;
    return ctx.startRendering().then(function (b) { return { buffer: b, count: rack.count, ms: ms, song: s, deck: d }; });
  };
  Sound.effects = function () { return Object.keys(FX); };
  Sound.loops = function () { return Object.keys(LOOPS); };
  Sound.stingers = function () { return Object.keys(STINGS); };
  Sound.instruments = function () { var V = foundry().V; return Object.keys(V).filter(function (n) { return !V[n].shot; }); };
  Sound.drums = function () { return Object.keys(DRUMS); };
  Sound.foundry = foundry; Sound.trims = TRIM;
  Sound.compile = compile;

  PK.Sound = Sound;
})(typeof window !== 'undefined' ? window : globalThis);
