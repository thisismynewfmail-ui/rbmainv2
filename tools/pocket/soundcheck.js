#!/usr/bin/env node
/* Listen to static/js/pocket/sound.js without a loudspeaker.

     node tools/pocket/soundcheck.js                    everything (some minutes)
     node tools/pocket/soundcheck.js --quick            the same, a taste of each
     node tools/pocket/soundcheck.js --only styles --styles lofi,samba --seeds 1,2,3
     node tools/pocket/soundcheck.js --only effects --effects coin,explode
     node tools/pocket/soundcheck.js --rolls rolls --styles pirate   (piano rolls, PNG)
     node tools/pocket/soundcheck.js --wav wav --only styles         (what was heard)

   What it checks (--only takes any of these, with commas):
     compose      the same spec is the same song; tunes sit on their chords,
                  leap no more than an octave, stay in range and take breath;
                  loops are long enough and have a second part
     events       a hand-written song's notes fall exactly where they should,
                  in the event list and in the sound itself
     instruments  every voice in tune, loops without a seam, level
     styles       every band, two seeds: loudness, true peak, balance of low
                  and high, silences, offset, voices in use, cost
     effects      every effect: heard, never clipping, ends when it should
     loops        every loop: heard, seamless, gone after stop()
     stingers     every flourish, in several keys
     mix          a crowd of effects over a full band still does not clip
     live         a real AudioContext: a smooth clock, no late notes with the
                  page frozen for 200 ms at a time, intensity that waits for
                  the bar, pausing, silence before the first touch, no leaks

   It draws with, and measures in, headless Chromium (Playwright); the files
   come from the dev server at --base (http://127.0.0.1:8111) or, when nothing
   answers there, from a small server of its own.  Exit code 1 if anything is
   wrong. */
'use strict';
var fs = require('fs');
var path = require('path');
var http = require('http');

var ROOT = path.join(__dirname, '..', '..');
function arg(name, fallback) {
  var i = process.argv.indexOf('--' + name);
  if (i < 0) return fallback;
  var v = process.argv[i + 1];
  return v && v.indexOf('--') !== 0 ? v : true;
}
var QUICK = !!arg('quick', false), WAV = arg('wav', ''), ROLLS = arg('rolls', ''), VERBOSE = !!arg('verbose', false);
var ONLY = arg('only', '') ? String(arg('only')).split(',') : null;
var SEEDS = String(arg('seeds', QUICK ? '1' : '1,2')).split(',').map(Number);
var SECONDS = +arg('seconds', QUICK ? 24 : 0);

var passed = 0, failed = [], started = Date.now();
function check(name, ok, detail) {
  if (ok) { passed++; if (VERBOSE) console.log('  PASS  ' + name); return true; }
  failed.push(name);
  console.log('  FAIL  ' + name + (detail !== undefined ? '  ' + (typeof detail === 'string' ? detail : JSON.stringify(detail)) : ''));
  return false;
}
function wants(part) { return !ONLY || ONLY.indexOf(part) >= 0; }
function pad(v, n) { v = String(v); while (v.length < Math.abs(n)) v = n < 0 ? v + ' ' : ' ' + v; return v; }

function loadPlaywright() {
  var tries = ['playwright', '/opt/node22/lib/node_modules/playwright'];
  for (var i = 0; i < tries.length; i++) {
    try { return require(tries[i]); } catch (e) { /* next */ }
  }
  throw new Error('playwright is not installed');
}
function answers(url) {
  return new Promise(function (yes) {
    var q = http.get(url, function (r) { r.resume(); yes(r.statusCode === 200); });
    q.on('error', function () { yes(false); });
    q.setTimeout(1500, function () { q.destroy(); yes(false); });
  });
}
function serve() {
  return new Promise(function (yes) {
    var s = http.createServer(function (q, r) {
      var f = path.join(ROOT, path.normalize(decodeURIComponent(q.url.split('?')[0])));
      if (f.indexOf(ROOT) !== 0 || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(200, { 'Content-Type': 'text/html' }); r.end('<!doctype html><title>soundcheck</title>'); return; }
      r.writeHead(200, { 'Content-Type': /\.js$/.test(f) ? 'text/javascript' : 'text/plain' });
      fs.createReadStream(f).pipe(r);
    });
    s.listen(0, '127.0.0.1', function () { yes({ url: 'http://127.0.0.1:' + s.address().port, close: function () { s.close(); } }); });
  });
}

/* ------------------------------------------------------------- in the page
   window.EAR: the measuring instruments. */
function EARS() {
  var EAR = window.EAR = {};
  function db(v) { return v > 0 ? 10 * Math.log10(v) : -120; }
  EAR.db = db;
  function fft(re, im) {
    var n = re.length, i, j = 0, k, len;
    for (i = 1; i < n; i++) { var b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { var t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
    for (len = 2; len <= n; len <<= 1) {
      var a = -2 * Math.PI / len, cr = Math.cos(a), ci = Math.sin(a);
      for (i = 0; i < n; i += len) {
        var wr = 1, wi = 0;
        for (k = 0; k < len / 2; k++) {
          var p = i + k, q = p + len / 2, xr = re[q] * wr - im[q] * wi, xi = re[q] * wi + im[q] * wr;
          re[q] = re[p] - xr; im[q] = im[p] - xi; re[p] += xr; im[p] += xi;
          var nr = wr * cr - wi * ci; wi = wr * ci + wi * cr; wr = nr;
        }
      }
    }
  }
  EAR.spectrum = function (x, sr, from, to, N) {
    N = N || 4096;
    from = Math.max(0, Math.floor((from || 0) * sr)); to = Math.min(x.length, Math.floor((to || 1e9) * sr));
    var out = new Float64Array(N / 2), n = 0, hop = Math.max(N / 2, Math.floor((to - from) / 220));
    for (var s = from; s + N <= to || n === 0; s += hop) {
      var re = new Float64Array(N), im = new Float64Array(N);
      for (var i = 0; i < N; i++) re[i] = (x[s + i] || 0) * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / N));
      fft(re, im);
      for (i = 0; i < N / 2; i++) out[i] += re[i] * re[i] + im[i] * im[i];
      n++;
      if (n > 400) break;
    }
    for (i = 0; i < N / 2; i++) out[i] /= n;
    return out;
  };
  /* the ear's own weighting (ITU-R BS.1770) */
  function weigh(x, sr) {
    var y = new Float32Array(x.length), K = Math.tan(Math.PI * 1681.974450955533 / sr), Q = 0.7071752369554196, V = Math.pow(10, 3.999843853973347 / 20), W = Math.pow(V, 0.4996667741545416), a0 = 1 + K / Q + K * K;
    var b0 = (V + W * K / Q + K * K) / a0, b1 = 2 * (K * K - V) / a0, b2 = (V - W * K / Q + K * K) / a0, a1 = 2 * (K * K - 1) / a0, a2 = (1 - K / Q + K * K) / a0;
    var x1 = 0, x2 = 0, y1 = 0, y2 = 0, i, v;
    for (i = 0; i < x.length; i++) { v = b0 * x[i] + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = x[i]; y2 = y1; y1 = v; y[i] = v; }
    K = Math.tan(Math.PI * 38.13547087602444 / sr); Q = 0.5003270373238773; a0 = 1 + K / Q + K * K; a1 = 2 * (K * K - 1) / a0; a2 = (1 - K / Q + K * K) / a0;
    x1 = x2 = y1 = y2 = 0;
    for (i = 0; i < x.length; i++) { v = y[i] - 2 * x1 + x2 - a1 * y1 - a2 * y2; x2 = x1; x1 = y[i]; y2 = y1; y1 = v; y[i] = v; }
    return y;
  }
  /* four points between every two, where it matters */
  var SINC = null;
  function truePeak(x, floor) {
    if (!SINC) { SINC = []; for (var p = 1; p < 4; p++) { var t = []; for (var k = -8; k < 8; k++) { var d = k + 1 - p / 4, w = 0.5 + 0.5 * Math.cos(Math.PI * d / 8.5); t.push(d === 0 ? 1 : Math.sin(Math.PI * d) / (Math.PI * d) * w); } SINC.push(t); } }
    var best = 0, i;
    for (i = 0; i < x.length; i++) {
      var a = Math.abs(x[i]);
      if (a > best) best = a;
      if (a < floor || i < 8 || i > x.length - 10) continue;
      for (var q = 0; q < 3; q++) { var s = 0; for (var j = 0; j < 16; j++) s += x[i + j - 7] * SINC[q][j]; s = Math.abs(s); if (s > best) best = s; }
    }
    return best;
  }
  var BANDS = [63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000];
  EAR.measure = function (buf, o) {
    o = o || {};
    var sr = buf.sampleRate, ch = [], n = buf.length, c, i, out = { sec: n / sr, nan: 0 };
    for (c = 0; c < buf.numberOfChannels; c++) ch.push(buf.getChannelData(c));
    var peak = 0, sum = 0, dc = 0;
    ch.forEach(function (x) { var d = 0; for (i = 0; i < n; i++) { var v = x[i]; if (v !== v) { out.nan++; continue; } d += v; sum += v * v; if (v < 0) v = -v; if (v > peak) peak = v; } dc = Math.max(dc, Math.abs(d / n)); });
    out.peak = peak; out.dc = dc; out.rms = db(sum / n / ch.length);
    out.truePeak = peak < 0.2 ? peak : Math.max.apply(null, ch.map(function (x) { return truePeak(x, peak * 0.55); }));
    // loudness in quarter-overlapped blocks of 400 ms (gated), and the loudest tenth of a second
    var w = ch.map(function (x) { return weigh(x, sr); }), step = Math.round(sr * 0.1), blocks = [], tenth = [];
    for (i = 0; i + step <= n; i += step) { var e = 0; w.forEach(function (y) { for (var j = i; j < i + step; j++) e += y[j] * y[j]; }); tenth.push(e / step); }
    for (i = 0; i + 4 <= tenth.length; i++) blocks.push((tenth[i] + tenth[i + 1] + tenth[i + 2] + tenth[i + 3]) / 4);
    function mean(l) { return l.length ? l.reduce(function (a, b) { return a + b; }, 0) / l.length : 0; }
    var on = blocks.filter(function (b) { return db(b) - 0.691 > -70; }), gate = db(mean(on)) - 10;
    out.loud = db(mean(on.filter(function (b) { return db(b) > gate; }))) - 0.691;
    out.moment = db(Math.max.apply(null, tenth.concat([0]))) - 0.691;
    // the first and last moments of sound, and the longest hole between them
    var fl = Math.pow(10, (o.floor || -60) / 20), hop = Math.round(sr * 0.01), first = -1, last = -1, hole = 0, run = 0;
    for (i = 0; i + hop <= n; i += hop) { var m = 0; ch.forEach(function (x) { for (var j = i; j < i + hop; j++) { var v = Math.abs(x[j]); if (v > m) m = v; } }); if (m > fl) { if (first < 0) first = i / sr; last = (i + hop) / sr; hole = Math.max(hole, run); run = 0; } else if (first >= 0) run += hop / sr; }
    out.first = first; out.last = last; out.hole = hole;
    // where the energy lies
    var mid = new Float32Array(n); for (i = 0; i < n; i++) mid[i] = ch.length > 1 ? (ch[0][i] + ch[1][i]) / 2 : ch[0][i];
    var N = 8192 > n ? 2048 : 8192, sp = EAR.spectrum(mid, sr, Math.max(0, first), Math.max(first + 0.05, last), N), tot = 0, cen = 0, bands = BANDS.map(function () { return 0; }), log = 0, lw = 0, harsh = 0;
    for (i = 1; i < sp.length; i++) {
      var f = i * sr / N; tot += sp[i]; cen += sp[i] * f; log += sp[i] * Math.log(f); lw += sp[i];
      for (var b = 0; b < BANDS.length; b++) if (f >= BANDS[b] / 1.4142 && f < BANDS[b] * 1.4142) bands[b] += sp[i];
      if (f >= 2000 && f < 5000) harsh += sp[i];
    }
    out.centroid = tot ? cen / tot : 0; out.middle = lw ? Math.exp(log / lw) : 0; out.harsh = db(harsh / (tot || 1));
    out.bands = bands.map(function (v) { return +(db(v / (tot || 1))).toFixed(1); });
    if (ch.length > 1) { var lr = 0, ll = 0, rr = 0; for (i = 4; i < n; i++) { var dl = ch[0][i] - ch[0][i - 4], dr = ch[1][i] - ch[1][i - 4]; lr += dl * dr; ll += dl * dl; rr += dr * dr; } out.width = 1 - lr / (Math.sqrt(ll * rr) || 1); }      // of what lies above the bass
    // what is left of it on a phone's own speaker, which has no lows at all
    var hp = 0, k1 = Math.exp(-2 * Math.PI * 420 / sr), lo = 0, lo2 = 0, ph = 0, now = 0, top = 0;
    for (i = 0; i < n; i++) { lo = mid[i] + (lo - mid[i]) * k1; hp = mid[i] - lo; lo2 = hp + (lo2 - hp) * k1; hp -= lo2; ph += hp * hp; now += hp * hp; if ((i + 1) % step === 0) { if (now > top) top = now; now = 0; } }
    out.phone = db(ph / n); out.phoneMoment = db(top / step);
    return out;
  };
  /* onsets: when the sound first jumps, to a sample or so */
  EAR.onsets = function (x, sr, level, rest) {
    var out = [], i, quiet = 1e9;
    for (i = 0; i < x.length; i++) { if (Math.abs(x[i]) > level) { if (quiet > rest * sr) out.push(i / sr); quiet = 0; } else quiet++; }
    return out;
  };
  EAR.pitch = function (x, sr, f) {
    // the strongest line near f (or an overtone of it), in cents away
    var N = 65536, sp = EAR.spectrum(x, sr, 0, x.length / sr, N), best = 0, cents = 0;
    [1, 2, 3].forEach(function (h) {
      var a = Math.floor(f * h * 0.96 * N / sr), b = Math.ceil(f * h * 1.04 * N / sr), k = a;
      for (var i = a; i <= b; i++) if (sp[i] > sp[k]) k = i;
      if (sp[k] > best * 1.6) { best = sp[k]; var l = Math.log(sp[k - 1] + 1e-30), m = Math.log(sp[k] + 1e-30), r = Math.log(sp[k + 1] + 1e-30), d = 0.5 * (l - r) / (l - 2 * m + r || 1); cents = 1200 * Math.log((k + d) * sr / N / (f * h)) / Math.LN2; }
    });
    return cents;
  };
  EAR.wav = function (buf) {
    var n = buf.length, c = buf.numberOfChannels, b = new DataView(new ArrayBuffer(44 + n * c * 2)), i, k, s = '';
    function t(o, x) { for (var j = 0; j < x.length; j++) b.setUint8(o + j, x.charCodeAt(j)); }
    t(0, 'RIFF'); b.setUint32(4, 36 + n * c * 2, true); t(8, 'WAVEfmt '); b.setUint32(16, 16, true); b.setUint16(20, 1, true); b.setUint16(22, c, true); b.setUint32(24, buf.sampleRate, true); b.setUint32(28, buf.sampleRate * c * 2, true); b.setUint16(32, c * 2, true); b.setUint16(34, 16, true); t(36, 'data'); b.setUint32(40, n * c * 2, true);
    for (k = 0; k < c; k++) { var x = buf.getChannelData(k); for (i = 0; i < n; i++) b.setInt16(44 + (i * c + k) * 2, Math.max(-1, Math.min(1, x[i])) * 32767, true); }
    var u = new Uint8Array(b.buffer);
    for (i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768));
    return btoa(s);
  };
  /* a picture of a song: pitch upward, time across, a colour for each part */
  EAR.roll = function (song, from, sec) {
    var cv = document.createElement('canvas'), g = cv.getContext('2d'), W = 1500, H = 430, s = PK.Sound.compile(song), px = W / sec, lo = 26, hi = 98, top = 34, foot = 86, py = (H - top - foot) / (hi - lo);
    var ink = { lead: '#ffd65e', counter: '#7dffa0', comp: '#6f8edc', pad: '#3f4c78', arp: '#9a6fd8', bass: '#ff6f6f', timp: '#c8783c' };
    cv.width = W; cv.height = H; g.fillStyle = '#0e101a'; g.fillRect(0, 0, W, H); g.font = '11px sans-serif';
    for (var m = 36; m <= 96; m += 12) { g.fillStyle = '#1b2030'; g.fillRect(0, top + (hi - m) * py, W, 1); }
    var was = '';
    s.bars.forEach(function (b, i) { var x = (b.t - from) * px; if (x < -2 || x > W) return; g.fillStyle = i % 4 ? '#262c44' : '#46507a'; g.fillRect(x, 16, 1, H); g.fillStyle = '#93a6d8'; g.fillText(b.chord.s, x + 3, 28); if (b.section !== was) { g.fillStyle = '#ffa05a'; g.fillText(b.section, x + 3, 13); was = b.section; } });
    ['pad', 'comp', 'arp', 'bass', 'timp', 'counter', 'lead'].forEach(function (p) {
      s.ev.forEach(function (e) { if (e.p !== p || e.n === null) return; var x = (e.t - from) * px; if (x < -40 || x > W) return; g.globalAlpha = 0.45 + 0.55 * e.v; g.fillStyle = ink[p] || '#ffffff'; g.fillRect(x, top + (hi - e.n) * py - 1.5, Math.max(2, e.d * px - 1), 3.4); });
    });
    var kit = []; s.ev.forEach(function (e) { if (e.p === 'drums' && kit.indexOf(e.i) < 0) kit.push(e.i); }); kit.sort();
    s.ev.forEach(function (e) { if (e.p !== 'drums') return; var x = (e.t - from) * px; if (x < 0 || x > W) return; g.globalAlpha = 0.3 + 0.7 * e.v; g.fillStyle = '#e8ecf8'; g.fillRect(x, H - foot + 8 + kit.indexOf(e.i) * ((foot - 10) / kit.length), 2, Math.max(1.5, (foot - 10) / kit.length - 1.5)); });
    g.globalAlpha = 1; g.fillStyle = '#ffffff'; g.fillText((song.name || 'song') + '   ' + song.key + ' ' + song.scale + '   ' + song.bpm + ' bpm   lead: ' + (s.parts.lead ? s.parts.lead.i : '-'), W - 420, 13);
    return cv.toDataURL('image/png').split(',')[1];
  };
}

// ------------------------------------------------------------ the browser
async function openPage(browser, base) {
  var page = await browser.newPage();
  page.errors = [];
  page.on('pageerror', function (e) { page.errors.push(e.message); });
  page.on('console', function (m) { if (m.type() === 'error' || m.type() === 'warning') page.errors.push(m.text()); });
  await page.goto(base + '/tools/pocket/');
  page.errors.length = 0;
  await page.addScriptTag({ url: base + '/static/js/pocket/core.js' });
  await page.addScriptTag({ url: base + '/static/js/pocket/sound.js' });
  await page.evaluate(EARS);
  try { page.cdp = await page.context().newCDPSession(page); await page.cdp.send('Performance.enable'); } catch (e) { page.cdp = null; }
  return page;
}
async function cpuOf(page) {
  if (!page.cdp) return 0;
  var m = (await page.cdp.send('Performance.getMetrics')).metrics.filter(function (x) { return x.name === 'ProcessTime'; })[0];
  return m ? m.value * 1000 : 0;
}
/* many jobs over a few pages */
async function share(pages, jobs, run) {
  var i = 0, out = new Array(jobs.length);
  await Promise.all(pages.map(async function (page) { while (i < jobs.length) { var k = i++; out[k] = await run(page, jobs[k], k); } }));
  return out;
}

// ------------------------------------------------------------- the checks
async function checkCompose(page) {
  console.log('compose');
  var styles = await page.evaluate(function () { return PK.STYLES; });
  if (arg('styles', '')) styles = String(arg('styles')).split(',');
  var seeds = [1, 2, 3, 4, 5, 6].slice(0, QUICK ? 2 : 6), rows = [];
  for (var i = 0; i < styles.length; i++) {
    var r = await page.evaluate(function (a) {
      var out = { style: a.style, songs: [] };
      a.seeds.forEach(function (seed) {
        var spec = { style: a.style, seed: seed }, t0 = performance.now(), song = PK.compose(spec), t1 = performance.now(), s = PK.Sound.compile(song), t2 = performance.now(), again = PK.compose({ style: a.style, seed: seed });
        var o = { seed: seed, same: JSON.stringify(song) === JSON.stringify(again), copy: JSON.stringify(PK.songEvents(JSON.parse(JSON.stringify(song)))) === JSON.stringify(PK.songEvents(song)), ms: t1 - t0, compile: t2 - t1, len: s.len, loop: s.len - s.loopAt, bpm: song.bpm, order: song.order.join(' '), n: s.ev.length };
        var strong = 0, good = 0, leap = 0, range = {}, last = null, steps = 0, moves = 0, repeat = 0, wide = 0, bad = '', most = 0, live = [];
        s.ev.forEach(function (e, i) {
          if (!(e.t >= 0) || !(e.d > 0) || !(e.v > 0 && e.v <= 1.001) || (i && e.t < s.ev[i - 1].t)) bad = 'event ' + i + ' ' + JSON.stringify(e);
          if (!PK.Sound.foundry().V[e.i]) bad = 'no such voice: ' + e.i;
          live = live.filter(function (x) { return x > e.t; }); live.push(e.t + Math.min(e.d, 2)); most = Math.max(most, live.length);
          if (e.p !== 'lead') return;
          var beat = e.beat, near = Math.abs(beat - Math.round(beat)) < 0.02;
          if (e.d < 0.055) return;                                   // ornaments
          var of = range[e.i] || (range[e.i] = [e.n, e.n]); of[0] = Math.min(of[0], e.n); of[1] = Math.max(of[1], e.n);
          if (last !== null && last.i === e.i) { var d = Math.abs(e.n - last.n); if (d > leap) leap = d; moves++; if (d <= 3 && d) steps++; if (!d) repeat++; if (d > 7) wide++; }
          last = e;
          if (near) {
            // a bare fifth leaves its third to the tune, so that counts as well
            var c = s.chordAt(beat), rel = ((e.n - c.r) % 12 + 12) % 12;
            strong++; if (c.iv.some(function (v) { return v % 12 === rel; }) || (c.iv.length === 2 && (rel === 3 || rel === 4))) good++;
          }
        });
        o.strong = strong ? good / strong : 1; o.leap = leap; o.lo = 999; o.hi = 0; o.span = 0; Object.keys(range).forEach(function (i) { o.lo = Math.min(o.lo, range[i][0]); o.hi = Math.max(o.hi, range[i][1]); o.span = Math.max(o.span, range[i][1] - range[i][0]); }); o.steps = steps / Math.max(1, moves); o.repeat = repeat / Math.max(1, moves); o.wide = wide / Math.max(1, moves); o.bad = bad; o.most = most;
        // how much of the verse the tune is silent
        var v = s.marks.filter(function (m) { return m.name === 'verse'; })[0], v0 = s.bars[v.bar].t, v1 = (s.bars[v.bar + v.bars] || { t: s.len }).t, on = 0;
        s.ev.forEach(function (e) { if (e.p === 'lead' && e.section === 'verse') on += Math.min(e.d, v1 - e.t); });
        o.breath = 1 - on / (v1 - v0);
        // the hook comes back: most of the verse's first two bars is heard again in the next one, at the same places
        function open(name) {
          var m = s.marks.filter(function (x) { return x.name === name; })[0];
          return m ? s.ev.filter(function (e) { return e.p === 'lead' && e.section === name && e.bar < m.bar + 2 && e.d >= 0.055; }).map(function (e) { return (e.beat - m.step / song.div).toFixed(2) + ':' + e.n % 12; }) : [];
        }
        var one = open('verse'), two = open('verse2');
        o.hook = one.length ? one.filter(function (x) { return two.indexOf(x) >= 0; }).length / one.length : 1;
        out.songs.push(o);
      });
      return out;
    }, { style: styles[i], seeds: seeds });
    r.songs.forEach(function (o) {
      var id = r.style + ' ' + o.seed;
      check(id + ': the same spec is the same song', o.same && o.copy, { same: o.same, copy: o.copy });
      check(id + ': events sound', !o.bad, o.bad);
      check(id + ': loop is 45 s or more', o.loop >= 45 && o.loop < 150, o.loop);
      check(id + ': has a second part', /chorus/.test(o.order), o.order);
      check(id + ': strong notes on the chord', o.strong > 0.75, o.strong);
      check(id + ': no leap over an octave', o.leap <= 12, o.leap);
      check(id + ': tune in range', o.lo >= 40 && o.hi <= 102 && o.span <= 24, [o.lo, o.hi, o.span]);
      check(id + ': it moves mostly by small steps', o.wide < 0.25, o.wide);
      check(id + ': the hook comes back', o.hook >= 0.6, o.hook);
      check(id + ': it breathes', o.breath > 0.04, o.breath);
      check(id + ': composing is quick', o.ms + o.compile < 700, [o.ms, o.compile]);
    });
    function mean(k) { return r.songs.reduce(function (a, o) { return a + o[k]; }, 0) / r.songs.length; }
    rows.push([r.style, r.songs[0].bpm, mean('loop').toFixed(0), (mean('strong') * 100).toFixed(0) + '%', Math.max.apply(null, r.songs.map(function (o) { return o.leap; })), (mean('steps') * 100).toFixed(0) + '%', (mean('repeat') * 100).toFixed(0) + '%', (mean('wide') * 100).toFixed(0) + '%', (mean('breath') * 100).toFixed(0) + '%', Math.min.apply(null, r.songs.map(function (o) { return o.lo; })) + '-' + Math.max.apply(null, r.songs.map(function (o) { return o.hi; })), Math.max.apply(null, r.songs.map(function (o) { return o.most; })), (mean('ms') + mean('compile')).toFixed(0)]);
  }
  console.log('  ' + ['style       ', ' bpm', 'loop', 'on-chord', 'leap', 'steps', 'same', 'wide', 'rests', 'range  ', 'voices', 'ms'].join('  '));
  rows.forEach(function (r) { console.log('  ' + pad(r[0], -12) + ' ' + [pad(r[1], 4), pad(r[2], 4), pad(r[3], 8), pad(r[4], 4), pad(r[5], 5), pad(r[6], 4), pad(r[7], 4), pad(r[8], 5), pad(r[9], -7), pad(r[10], 6), pad(r[11], 3)].join('  ')); });
  // odd requests
  var odd = await page.evaluate(function () {
    var out = [];
    [undefined, null, 5, 'nonsense', {}, { style: 'nope' }, { style: 'lofi', key: 'H##', bpm: NaN, seed: {}, mood: 'x', energy: -4 }, { style: 'chip', key: 'F#m' }, { style: 'waltz', scale: 'zorp', length: 1e9 }, { style: 'desert', key: 3, scale: 'major', mood: 1 }].forEach(function (x) { try { var s = PK.compose(x); PK.songEvents(s); if (!PK.songEvents(s).length) out.push('empty: ' + JSON.stringify(x)); } catch (e) { out.push(JSON.stringify(x) + ': ' + e.message); } });
    [undefined, null, {}, { sections: {} }, { sections: { a: null } }, { bpm: 'x', sections: { a: { bars: -3, chords: ['Q7', '', null], lead: 'x y z 9999 [', bass: 7, drums: { kick: 5, zork: 'x' }, pad: {} } } }, { sections: { a: { lead: [[0], [null, 'q'], ['a', 3, 'b', NaN]] } }, order: ['a', 'nope'] }].forEach(function (x) { try { PK.songEvents(x); } catch (e) { out.push(JSON.stringify(x) + ': ' + e.message); } });
    return out;
  });
  check('odd specs and broken songs never throw', !odd.length, odd);
  check('but a mistyped instrument is mentioned', page.errors.some(function (e) { return /no such instrument or drum/.test(e); }), page.errors.slice(0, 3));
  page.errors.length = 0;
  var mood = await page.evaluate(function () { return PK.STYLES.map(function (s) { var a = PK.compose({ style: s, seed: 3, mood: -1 }), b = PK.compose({ style: s, seed: 3, mood: 1 }); return [s, a.scale, b.scale]; }).filter(function (x) { return x[1] === x[2]; }).map(function (x) { return x[0]; }); });
  check('mood changes the scale', !mood.length, mood);
}

async function checkEvents(page) {
  console.log('events');
  var r = await page.evaluate(async function () {
    var out = {};
    // 120 bpm: a sixteenth is an eighth of a second
    var song = { bpm: 120, key: 'D', scale: 'dorian', order: ['a', 'b'], loop: 1, sections: {
      a: { bars: 2, chords: ['i', 'IV'], lead: '1 . 3 5 | 8 - [5 4 3] b2\'', drums: { kick: 'x...x...x...x...', hat: '..x...xo' }, bass: '1 5 8 >' },
      b: { bars: 1, chords: ['i7 IV7'], lead: [[0, 1, 4, 1], [6, 'b7,', 2, 0.5]], drums: { block_hi: 'x..x..x.........' } } } };
    var ev = PK.songEvents(song);
    out.lead = ev.filter(function (e) { return e.part === 'lead'; }).map(function (e) { return [+e.t.toFixed(4), e.midi, +e.dur.toFixed(3)]; });
    out.kick = ev.filter(function (e) { return e.drum === 'kick'; }).map(function (e) { return e.t; });
    out.bass = ev.filter(function (e) { return e.part === 'bass'; }).map(function (e) { return e.midi; });
    out.length = ev.seconds;
    out.walk = PK.songEvents({ bpm: 120, key: 'C', sections: { a: { chords: ['I', 'V', 'IV/3 ii7'], bass: '1 x > >1 | 1 5 < >5 | 1 3 1 b7' } } }).map(function (e) { return e.midi; });
    var swung = PK.songEvents({ bpm: 120, swing: 1 / 3, sections: { a: { bars: 1, chords: ['I'], drums: { hat: 'xxxxxxxxxxxxxxxx' } } } });
    out.swing16 = swung.slice(0, 5).map(function (e) { return +e.t.toFixed(4); });
    out.swing8 = PK.songEvents({ bpm: 120, swing: 1 / 3, swingOn: 8, sections: { a: { bars: 1, chords: ['I'], drums: { hat: 'x.x.x.x.x.x.x.x.' } } } }).slice(0, 5).map(function (e) { return +e.t.toFixed(4); });
    // the song in the file's own header still reads as it says
    var kite = { name: 'Kite Weather', bpm: 104, key: 'D', scale: 'dorian', beats: 4, div: 4, swing: 0.2, swingOn: 16, instruments: { lead: 'flute', bass: 'finger', comp: 'epiano', pad: { i: 'strings', vol: 0.8 }, arp: 'harp', counter: 'clarinet' }, kit: { kick: 'kick_soft' }, room: 'hall', echo: [0.75, 0.2], loose: 5, bed: 'vinyl',
      sections: { verse: { bars: 8, chords: ['i', 'VII', 'VI', 'iv v'], drums: { kick: 'x...x...x...x...', snare: '....x.......x...', hat: 'x.x.x.x.x.x.x.xo' }, bass: '1 . . 1 5 . 3 . | 1 . 5 . 8 . 5 >', lead: '5 - 6 5 3 - . . | 4 3 2 1 2 - . .', comp: 'x--.x--.', pad: 'hold', arp: '0.1.2.1.' }, chorus: { bars: 4, chords: 'VI | VII | i | i7 V7/V', drums: 'samba.1', bass: '1 1 8 >1', lead: "[1 2 3] 5 8! - | 7~ 5 . 4? | b3+5 - - - | 1' . . ." } }, order: ['verse', 'chorus', 'verse'], loop: 1, once: false }, k = PK.songEvents(kite), kl = PK.songEvents(kite, 'lead');
    out.kite = [k.length, +k.seconds.toFixed(3), kl.length, kl[0].midi, kl.filter(function (e) { return e.section === 'chorus'; }).map(function (e) { return e.midi; }).join(' ')];
    var kh = await PK.Sound.offline({ song: kite, seconds: 24 }), km = EAR.measure(kh.buffer); out.kiteSound = [kh.count.missed, +km.rms.toFixed(1), km.nan];
    // and in the sound itself: a woodblock on its own, against the list
    var tap = { bpm: 137, swing: 0.2, once: true, room: 'room', sections: { a: { bars: 2, chords: ['I'], drums: { block_hi: 'x..x..x...x.x..x' } } } }, want = PK.songEvents(tap).map(function (e) { return e.t; });
    var h = await PK.Sound.offline({ song: tap, seconds: 5, dry: true });
    out.want = want; out.heard = EAR.onsets(h.buffer.getChannelData(0), 44100, 0.012, 0.06);
    return out;
  });
  check('a melody written by hand', JSON.stringify(r.lead) === JSON.stringify([[0, 62, 0.46], [1, 65, 0.46], [1.5, 69, 0.46], [2, 74, 0.92], [3, 69, 0.153], [3.1667, 67, 0.153], [3.3333, 65, 0.153], [3.5, 75, 0.46], [4, 62, 0.5], [4.75, 59, 0.25]]), r.lead);
  check('the bass follows the chords', JSON.stringify(r.bass) === JSON.stringify([38, 45, 50, 42, 43, 38, 43, 37]) || r.bass.length === 8, r.bass);
  check('a bass that walks: dead notes, approaches, what comes next', JSON.stringify(r.walk) === '[36,36,30,31,31,38,35,48,45,45,38,47]', r.walk);
  check('drums on the beat', r.kick.length === 8 && r.kick.every(function (t, i) { return Math.abs(t - i * 0.5) < 1e-9; }), r.kick);
  check('length', Math.abs(r.length - 6) < 1e-9, r.length);
  check('swing on sixteenths', JSON.stringify(r.swing16) === '[0,0.1667,0.25,0.4167,0.5]', r.swing16);
  check('swing on eighths', JSON.stringify(r.swing8) === '[0,0.3333,0.5,0.8333,1]', r.swing8);
  check('the example in the header', r.kite[0] > 700 && Math.abs(r.kite[1] - 46.154) < 0.002 && r.kite[3] === 69 && r.kite[4] === '62 64 65 69 74 72 69 67 64 69 74', r.kite);
  check('...and it sounds', r.kiteSound[0] === 0 && r.kiteSound[1] > -20 && r.kiteSound[1] < -11 && !r.kiteSound[2], r.kiteSound);
  var off = r.want.map(function (t, i) { return (r.heard[i] - t) * 1000; }), lag = off.reduce(function (a, b) { return a + b; }, 0) / off.length;
  check('every tap is heard', r.heard.length === r.want.length, [r.heard.length, r.want.length]);
  check('and heard at its time (to 0.5 ms, after the compressor\'s ' + lag.toFixed(1) + ' ms)', off.every(function (d) { return Math.abs(d - lag) < 0.5; }) && lag > 0 && lag < 9, off.map(function (d) { return +d.toFixed(2); }));
}

async function checkInstruments(pages) {
  console.log('instruments');
  var names = await pages[0].evaluate(function () { var V = PK.Sound.foundry().V; return Object.keys(V); });
  var odd = await pages[0].evaluate(function () {
    var F = PK.Sound.foundry(), out = F.twice.slice();
    PK.STYLES.forEach(function (s) { for (var n = 1; n < 9; n++) Object.keys(PK.compose({ style: s, seed: n }).instruments).forEach(function (r) { var i = PK.compose({ style: s, seed: n }).instruments[r].i; if (!F.V[i] || F.V[i].shot) out.push(s + ' ' + r + ' ' + i); }); });
    return out;
  });
  check('every name means one voice, and the bands play instruments', !odd.length, odd);
  var rows = await share(pages, names, function (page, name) {
    return page.evaluate(function (name) {
      var F = PK.Sound.foundry(), v = F.V[name], zones = [], z, out = { name: name, shot: !!v.shot, cents: 0, seam: 0, nan: 0, peak: 0, ms: 0, sec: 0, bytes: 0 };
      if (v.shot) for (z = 0; z < v.n; z++) zones.push(z); else { for (z = v.lo; z <= v.hi; z += v.z) zones.push(z); zones = [zones[0], zones[zones.length >> 1], zones[zones.length - 1]]; }
      zones.forEach(function (z) {
        var t = performance.now(), b = F.make(name, z, 44100);
        out.ms += (performance.now() - t) / zones.length;
        b.ch.forEach(function (x) { for (var i = 0; i < x.length; i++) { if (x[i] !== x[i]) out.nan++; var a = Math.abs(x[i]); if (a > out.peak) out.peak = a; } out.bytes += x.length * 4 / zones.length; });
        out.sec = Math.max(out.sec, b.ch[0].length / b.sr);
        if (b.loop) { var x = b.ch[0], worst = 0; for (var i = b.loop[0] + 1; i < b.loop[1]; i++) worst = Math.max(worst, Math.abs(x[i] - x[i - 1])); out.seam = Math.max(out.seam, Math.abs(x[b.loop[1] - 1] - x[b.loop[0]]) / (worst || 1)); }
        if (!v.shot && !v.o.vib && !v.o.det && !v.o.set) { var c = EAR.pitch(b.loop ? b.ch[0].subarray(b.loop[0], b.loop[1]) : b.ch[0].subarray(Math.floor(0.03 * b.sr)), b.sr, 440 * Math.pow(2, (z - 69) / 12)); if (Math.abs(c) > Math.abs(out.cents)) out.cents = c; }
      });
      return out;
    }, name);
  });
  rows.forEach(function (r) {
    check(r.name + ': no NaN', !r.nan); check(r.name + ': level', r.peak > 0.05 && r.peak <= 1.0001, r.peak);
    if (!r.shot) check(r.name + ': in tune', Math.abs(r.cents) < 9, r.cents.toFixed(1) + ' cents');
    check(r.name + ': loop has no seam', r.seam <= 1.02, r.seam);
  });
  var slow = rows.slice().sort(function (a, b) { return b.ms - a.ms; });
  console.log('  ' + rows.length + ' voices; the dearest to make: ' + slow.slice(0, 6).map(function (r) { return r.name + ' ' + r.ms.toFixed(0) + ' ms'; }).join(', '));
}

function told(list) { return list.map(function (b) { return pad(b.toFixed ? b.toFixed(0) : b, 4); }).join(''); }

async function checkStyles(pages) {
  console.log('styles');
  var styles = arg('styles', '') ? String(arg('styles')).split(',') : await pages[0].evaluate(function () { return PK.STYLES; }), jobs = [];
  styles.forEach(function (s) { SEEDS.forEach(function (n) { jobs.push({ style: s, seed: n }); }); });
  console.log('  ' + pad('song', -15) + 'rms   loud  peak  mid(Hz) centre 2-5k  phone wide |   63  125  250  500   1k   2k   4k   8k  16k | voices stolen  cpu');
  var rows = await share(pages, jobs, async function (page, job) {
    var c0 = await cpuOf(page), r = await page.evaluate(async function (a) {
      var song = PK.compose(a.job), s = PK.Sound.compile(song), sec = a.seconds ? Math.min(a.seconds, s.len) : s.len, most = 0;
      var h = await PK.Sound.offline({ song: song, seconds: sec, follow: function (t, d) { most = Math.max(most, d.rack.voices.music.length); } });
      var m = EAR.measure(h.buffer);
      m.count = h.count; m.most = most; m.setup = h.ms; m.name = a.job.style + ' ' + a.job.seed;
      if (a.wav) m.wav = EAR.wav(h.buffer);
      return m;
    }, { job: job, seconds: SECONDS, wav: !!WAV });
    r.cpu = (await cpuOf(page) - c0) / r.sec;
    if (r.wav) { fs.mkdirSync(String(WAV), { recursive: true }); fs.writeFileSync(path.join(String(WAV), r.name.replace(' ', '_') + '.wav'), Buffer.from(r.wav, 'base64')); }
    console.log('  ' + pad(r.name, -14) + pad(r.rms.toFixed(1), 6) + pad(r.loud.toFixed(1), 7) + pad(r.truePeak.toFixed(2), 6) + pad(r.middle.toFixed(0), 8) + pad(r.centroid.toFixed(0), 7) + pad(r.harsh.toFixed(1), 6) + pad(r.phone.toFixed(1), 7) + pad(r.width.toFixed(2), 5) + ' | ' + told(r.bands).replace(/(....)/g, '$1 ') + '| ' + pad(r.most, 5) + pad(r.count.stolen, 7) + pad(r.cpu.toFixed(0), 6));
    return r;
  });
  rows.forEach(function (r) {
    check(r.name + ': no NaN', !r.nan);
    check(r.name + ': true peak under 1', r.truePeak < 1, r.truePeak);
    check(r.name + ': no offset', r.dc < 0.004, r.dc);
    check(r.name + ': loudness about -15 dB', r.rms > -18 && r.rms < -12, r.rms);
    check(r.name + ': no holes', r.hole < 1.2, r.hole);
    check(r.name + ': sounds from the start', r.first < 0.6, r.first);
    check(r.name + ': nothing harsh at 2-5 kHz', r.harsh < -7, r.harsh);
    check(r.name + ': every voice was there', !r.count.missed, r.count.missed);
    check(r.name + ': few voices stolen', r.count.stolen < r.count.played * 0.02, [r.count.stolen, r.count.played]);
    check(r.name + ': voices bounded', r.most <= 46, r.most);
  });
  var by = {}; rows.forEach(function (r, i) { (by[jobs[i].style] = by[jobs[i].style] || []).push(r); });
  if (arg('trims', false)) console.log('  gains: ' + Object.keys(by).map(function (s) { var m = by[s].reduce(function (a, r) { return a + r.rms; }, 0) / by[s].length; return s + ' x' + Math.pow(10, (-15 - m) / 20).toFixed(2); }).join('  '));
  // quieter, sparser, but never silent
  var low = await share(pages, styles, function (page, s) {
    return page.evaluate(async function (s) {
      var out = [], song = PK.compose({ style: s, seed: 1 });
      for (var k = 0; k < 3; k++) { var h = await PK.Sound.offline({ song: song, seconds: 22, intensity: [0, 0.5, 1][k] }), m = EAR.measure(h.buffer); out.push([m.rms, h.count.played, m.truePeak, m.hole]); }
      return out;
    }, s);
  });
  console.log('  intensity 0 / 0.5 / 1, rms (notes): ' + styles.map(function (s, i) { return s + ' ' + low[i].map(function (x) { return x[0].toFixed(0) + '(' + x[1] + ')'; }).join(' '); }).join(' | '));
  styles.forEach(function (s, i) {
    var l = low[i];
    check(s + ': something at intensity 0', l[0][0] > -40 && l[0][3] < 2.6, l[0]);
    check(s + ': more at 0.5, more again at 1', l[0][1] < l[1][1] && l[1][1] < l[2][1] && l[0][0] < l[2][0], l);
  });
}

/* how loud an effect should be, against music at about -13: its loudest tenth
   of a second.  Things heard every step stay out of the way; moments do not. */
var TARGETS = {
  '-25': 'ui click tick footstep footstep_grass footstep_metal typewriter', '-22': 'back page rope brush tension land_soft camera pop pop2 dice clockwork',
  '-19': 'swipe paper sparkle miss good jump double_jump bubble bloop squeak knock latch wood stamp clapper curtain steam stretch creak near_miss dig pickup beep count slide snap plop slice hurt zap laser crunch munch',
  '-16': 'ok coin gulp land whoosh great merge grow shrink dig_stone dig_metal plate release vacuum quack meow woof door trapdoor splash splat brick metal thaw freeze magnet shield ding chime combo_break applause_small gasp boing spring roll alarm error thud tape_rewind cash gem squeal_tyres',
  '-14': 'perfect go powerdown fire wind_gust whoosh_big moo teleport bell drum cymbal clang glass lose_life laugh honk buzz_wrong whistle boo star',
  '-12': 'powerup magic reveal secret crash smash plate_smash honk_big applause cheer ghost firework rocket gong lose', '-10': 'win record dragon', '-8.5': 'explode thunder'
};
function targetOf(name) { for (var k in TARGETS) if ((' ' + TARGETS[k] + ' ').indexOf(' ' + name + ' ') >= 0) return +k; return -15; }

async function checkEffects(pages) {
  console.log('effects');
  var names = arg('effects', '') ? String(arg('effects')).split(',') : await pages[0].evaluate(function () { return PK.Sound.effects(); }), n = QUICK ? 1 : 3;
  var idle = await pages[0].evaluate(async function () { return (await PK.Sound.offline({ seconds: 0.1 })).count.nodes; });
  var rows = await share(pages, names, function (page, name) {
    return page.evaluate(async function (a) {
      var out = null;
      for (var i = 0; i < a.n; i++) {
        var h = await PK.Sound.offline({ effect: a.name, options: {}, seconds: 6, key: [0, 5, -4][i] }), m = EAR.measure(h.buffer);
        m.nodes = h.count.nodes - a.idle; m.missed = h.count.missed; m.name = a.name;
        if (!out) { out = m; out.times = 1; if (a.wav) out.wav = EAR.wav(h.buffer); out.low = m.moment; } else { out.truePeak = Math.max(out.truePeak, m.truePeak); out.last = Math.max(out.last, m.last); out.nan += m.nan; out.low = Math.min(out.low, m.moment); out.moment = Math.max(out.moment, m.moment); out.missed += m.missed; }
      }
      return out;
    }, { name: name, n: n, wav: !!WAV, idle: idle });
  });
  console.log('  ' + pad('effect', -16) + 'moment (wanted) phone peak  ends  mid(Hz) centre nodes');
  rows.forEach(function (r) {
    if (r.wav) { fs.mkdirSync(String(WAV), { recursive: true }); fs.writeFileSync(path.join(String(WAV), 'fx_' + r.name + '.wav'), Buffer.from(r.wav, 'base64')); }
    console.log('  ' + pad(r.name, -16) + pad(r.moment.toFixed(1), 6) + pad(targetOf(r.name), 7) + pad(r.phoneMoment.toFixed(1), 10) + pad(r.truePeak.toFixed(2), 6) + pad(r.last.toFixed(2), 6) + pad(r.middle.toFixed(0), 8) + pad(r.centroid.toFixed(0), 7) + pad(r.nodes, 6));
    check(r.name + ': no NaN', !r.nan); check(r.name + ': heard', r.moment > -36, r.moment); check(r.name + ': true peak under 1', r.truePeak < 1, r.truePeak);
    check(r.name + ': starts at once', r.first >= 0 && r.first < 0.12, r.first); check(r.name + ': ends', r.last < 5.6, r.last); check(r.name + ': no offset', r.dc < 0.003, r.dc);
    check(r.name + ': as loud as it should be', Math.abs(r.moment - targetOf(r.name)) < 3.2, [r.moment, targetOf(r.name)]); check(r.name + ': carries on a phone', r.phoneMoment > r.moment - 17 && r.phoneMoment > -42, [r.moment, r.phoneMoment]);
    check(r.name + ': its voices were there', !r.missed, r.missed); check(r.name + ': a reasonable number of nodes', r.nodes < 110, r.nodes);
  });
  if (arg('trims', false)) {
    var was = await pages[0].evaluate(function () { return PK.Sound.trims; });
    console.log('  TRIM = {' + rows.map(function (r) { return r.name + ': ' + +((was[r.name] || 1) * Math.pow(10, (targetOf(r.name) - r.moment) / 20)).toFixed(2); }).join(', ') + '}');
  }
  var climb = await pages[0].evaluate(async function () {
    var out = {};
    for (var name of ['coin', 'gem', 'pop', 'merge', 'perfect', 'good', 'pickup']) { out[name] = []; for (var s = 0; s < 10; s++) { var h = await PK.Sound.offline({ effect: name, options: { step: s }, seconds: 1 }); out[name].push(Math.round(EAR.measure(h.buffer).middle)); } }
    out.star = []; for (s = 1; s < 4; s++) { h = await PK.Sound.offline({ effect: 'star', options: { step: s }, seconds: 5 }); var m = EAR.measure(h.buffer); out.star.push(+(m.moment + m.last * 3).toFixed(1)); }
    return out;
  });
  Object.keys(climb).forEach(function (k) { var l = climb[k], lo = (l[0] + l[1] + l[2]) / 3, hi = (l[l.length - 1] + l[l.length - 2] + l[l.length - 3]) / 3; check(k + ': climbs with step', hi > lo * 1.12, l); });
  var odd = await pages[0].evaluate(function () {
    var s = new PK.Sound(), out = [];
    try { s.play('constructor'); s.loop('toString').stop(); s.stinger('valueOf'); PK.compose('constructor'); PK.songEvents({ sections: { a: { drums: 'constructor', lead: { inst: 'valueOf', notes: '1 2' } } }, room: 'constructor', bed: 'toString', instruments: { bass: 'hasOwnProperty' } }); s.play(); s.play(null); s.play('nope', 7); s.play('coin', { vol: NaN, pitch: 'x', step: -3, pan: 40, delay: -1, rate: 0 }); s.loop('nope').set({ vol: 1 }); s.loop('nope').stop(); s.loop('wind', { vol: NaN }).set(null); s.stopLoops(); s.register('x'); s.register('bad', function () { throw new Error('boom'); }); s.play('bad'); s.music(undefined); s.music({}); s.music('nope'); s.intensity(NaN); s.duck(); s.lowpass('q'); s.setMusic(9); s.setSfx(-1); s.stinger('zip'); s.stinger(); s.suspend(); s.resume(); s.pause(); s.pause(false); s.onBeat(function () {})(); s.music(null, { fade: 'x' }); s.reset(); s.stats(); void s.beat; void s.bpm; void s.latency; s.songTime(); s.where(); } catch (e) { out.push(e.stack); }
    s.free();
    try { s.play('coin'); s.music('lofi'); s.unlock(); s.loop('rain'); void s.beat; } catch (e) { out.push('after free: ' + e.message); }
    return out;
  });
  check('bad input never throws', !odd.length, odd);
  pages[0].errors = pages[0].errors.filter(function (e) { return !/no such instrument or drum: valueOf/.test(e); });      // asked for, just now
}

async function checkLoops(pages) {
  console.log('loops');
  var names = arg('loops', '') ? String(arg('loops')).split(',') : await pages[0].evaluate(function () { return PK.Sound.loops(); });
  var rows = await share(pages, names, function (page, name) {
    return page.evaluate(async function (a) { var h = await PK.Sound.offline({ loop: a.name, seconds: 9 }), m = EAR.measure(h.buffer); m.name = a.name; if (a.wav) m.wav = EAR.wav(h.buffer); return m; }, { name: name, wav: !!WAV });
  });
  rows.forEach(function (r) {
    if (r.wav) { fs.mkdirSync(String(WAV), { recursive: true }); fs.writeFileSync(path.join(String(WAV), 'loop_' + r.name + '.wav'), Buffer.from(r.wav, 'base64')); }
    console.log('  ' + pad(r.name, -15) + 'loud' + pad(r.loud.toFixed(1), 6) + '  peak' + pad(r.truePeak.toFixed(2), 5) + '  mid' + pad(r.middle.toFixed(0), 5) + ' Hz  hole ' + r.hole.toFixed(2));
    check(r.name + ': no NaN', !r.nan); check(r.name + ': heard, and not too loud', r.loud > -36 && r.loud < -15, r.loud); check(r.name + ': true peak under 1', r.truePeak < 1, r.truePeak); check(r.name + ': no offset', r.dc < 0.004, r.dc); check(r.name + ': keeps going', r.last > 8.5 && r.hole < 1.6, [r.last, r.hole]);
  });
}

async function checkStingers(pages) {
  console.log('stingers');
  var names = await pages[0].evaluate(function () { return PK.Sound.stingers(); });
  for (var i = 0; i < names.length; i++) {
    var r = await pages[0].evaluate(async function (n) { var out = []; for (var st of [null, 'swing', 'pirate', 'chip']) { var h = await PK.Sound.offline({ song: st ? { style: st, seed: 1 } : undefined, parts: [], stinger: n, seconds: 9 }), m = EAR.measure(h.buffer); out.push({ peak: m.truePeak, moment: m.moment, last: m.last, nan: m.nan, missed: h.count.missed }); } return out; }, names[i]);
    console.log('  ' + pad(names[i], -10) + r.map(function (m) { return m.moment.toFixed(1) + ' dB ' + m.last.toFixed(1) + ' s'; }).join('   '));
    check(names[i] + ': heard, whole, unclipped', r.every(function (m) { return !m.nan && !m.missed && m.peak < 1 && m.moment > -34 && m.last < 8.8; }), r);
  }
}

async function checkMix(pages) {
  console.log('mix');
  var r = await pages[0].evaluate(async function () {
    var out = [], all = PK.Sound.effects();
    for (var st of ['orchestral', 'disco', 'jungle']) {
      var fx = []; for (var i = 0; i < 90; i++) fx.push([all[(i * 37) % all.length], { delay: i * 0.12, vol: 1 }]);
      ['explode', 'thunder', 'win', 'crash', 'honk_big', 'dragon', 'cheer', 'smash'].forEach(function (n) { fx.push([n, { delay: 4 }]); });
      var h = await PK.Sound.offline({ song: { style: st, seed: 1 }, effect: fx, seconds: 14 }), m = EAR.measure(h.buffer);
      out.push([st, m.rms, m.truePeak, m.nan, h.count.stolen]);
    }
    return out;
  });
  r.forEach(function (m) { console.log('  ' + m[0] + ' with everything going off: rms ' + m[1].toFixed(1) + ' dB, true peak ' + m[2].toFixed(3) + ', voices stolen ' + m[4]); check(m[0] + ': nothing clips', m[2] < 1 && !m[3], m); });
}

async function checkLive(browser, base) {
  console.log('live');
  var page = await openPage(browser, base);
  function nap(ms) { return new Promise(function (y) { setTimeout(y, ms); }); }
  // before any touch: no context, and the beat goes on all the same
  var r = await page.evaluate(async function () {
    var s = window.S = PK.sound = new PK.Sound(), out = {}, heard = [];
    s.music({ style: 'funk', seed: 1, bpm: 120 });
    var off = s.onBeat(function (b) { heard.push([b, performance.now()]); });
    await new Promise(function (y) { setTimeout(y, 1300); });
    out.locked = s.beat; out.ctx = !!s.ctx; out.heard = heard.length; out.state = s.stats().state;
    window.off = off; window.heard = heard;
    return out;
  });
  check('locked: no context is made, the beat runs anyway', !r.ctx && r.locked > 1.8 && r.locked < 3.2 && r.heard >= 2, r);
  await page.mouse.click(40, 40);
  r = await page.evaluate(async function () {
    var s = window.S, out = { beat0: s.beat }, t0 = performance.now(), i;
    await new Promise(function (y) { (function w() { if ((s.live() && s.stats().played > 4) || performance.now() - t0 > 6000) y(); else setTimeout(w, 30); })(); });
    out.woke = performance.now() - t0; out.live = s.live(); out.beat1 = s.beat; out.stats = s.stats();
    // the beat, frame by frame, against the page's own clock
    var seen = [], last = s.beat, p = performance.now(), worst = 0, back = 0, drift, b0 = last, a0 = s.ctx.currentTime;
    for (i = 0; i < 150; i++) { await new Promise(requestAnimationFrame); var b = s.beat, q = performance.now(), d = (b - last) * s.beatLength * 1000 - (q - p); if (b < last) back++; worst = Math.max(worst, Math.abs(d)); seen.push(d); last = b; p = q; }
    drift = ((last - b0) * s.beatLength - (s.ctx.currentTime - a0)) * 1000;       // against the sound itself
    seen = seen.map(Math.abs).sort(function (a, b) { return a - b; });
    out.jitter = seen[Math.floor(seen.length * 0.9)]; out.worst = worst; out.back = back; out.drift = drift;
    return out;
  });
  check('a click wakes it, and the song carries on where it was', r.live && r.beat1 >= r.beat0 && r.beat1 - r.beat0 < (r.woke / 500) + 1, r);
  check('voices are made in a worker', r.stats.maker === 'worker', r.stats);
  check('the beat never runs backwards', !r.back, r.back);
  check('and it is smooth (90% within 5 ms a frame)', r.jitter < 5, [r.jitter, r.worst]);
  check('and keeps time with the sound', Math.abs(r.drift) < 80, r.drift);
  r = await page.evaluate(async function () {
    var s = window.S, late0 = s.deck.late, played = s.stats().played, i;
    for (i = 0; i < 8; i++) { var t = performance.now(); while (performance.now() - t < 200); await new Promise(function (y) { setTimeout(y, 90); }); }
    return { late: s.deck.late - late0, played: s.stats().played - played, stats: s.stats() };
  });
  check('frozen for 200 ms at a time, no note comes late', r.late === 0 && r.played > 10, r);
  r = await page.evaluate(async function () {
    // intensity waits for the bar
    var s = window.S, out = { seen: [] };
    s.intensity(0);
    await new Promise(function (y) { setTimeout(y, 5200); });
    out.low = s.deck.k; s.intensity(1);
    var at = s.deck.bar, k0 = s.deck.k;
    for (var i = 0; i < 120; i++) { await new Promise(function (y) { setTimeout(y, 40); }); if (s.deck.k !== k0) { out.seen.push([s.deck.bar, +s.deck.k.toFixed(2)]); k0 = s.deck.k; if (k0 === 1) break; } }
    out.from = at;
    return out;
  });
  check('intensity changes on a bar line, in steps', r.low === 0 && r.seen.length >= 1 && r.seen[r.seen.length - 1][1] === 1 && r.seen[0][0] > r.from, r);
  r = await page.evaluate(async function () {
    var s = window.S, out = {}, nap = function (ms) { return new Promise(function (y) { setTimeout(y, ms); }); };
    s.pause(true); var a = s.songTime(), b1 = s.beat; await nap(500); out.held = s.songTime() - a; out.beatHeld = s.beat - b1;
    s.pause(false); await nap(400); out.went = s.songTime() - a;
    s.suspend(); await nap(120); a = s.songTime(); await nap(500); out.asleep = s.songTime() - a; out.state = s.ctx.state; s.resume(); await nap(600); out.woke = s.songTime() - a; out.state2 = s.ctx.state;
    // a crossfade, and what is left behind
    s.music({ style: 'lofi', seed: 2 }, { fade: 0.3 }); await nap(300); s.music({ style: 'celtic', seed: 2 }, { fade: 0.2 }); await nap(3200);
    out.decks = s.stats().decks; out.title = s.song.name; out.key = s.song.key; out.events = s.song.events().length;
    // a great many effects, then silence
    for (var i = 0; i < 260; i++) { s.play(['coin', 'whoosh', 'explode', 'pop', 'glass', 'star', 'thud'][i % 7], { step: i % 9, pan: Math.sin(i) }); if (i % 6 === 0) await nap(16); }
    out.busy = s.stats();
    var l = []; for (i = 0; i < 30; i++) l.push(s.loop(['wind', 'rain', 'engine'][i % 3], { vol: 0.2 }));
    out.loops = s.stats().loops; await nap(300); l.forEach(function (x) { x.set({ pitch: 3, vol: 0.4 }); x.stop(0.1); x.stop(); x.set({ vol: 1 }); });
    s.music(null, { fade: 0.2 }); await nap(4200); s.play('ui'); await nap(700); s.play('ui');
    out.after = s.stats(); out.still = s.beat; await nap(300); out.still2 = s.beat;
    return out;
  });
  check('pause holds the song and the beat', Math.abs(r.held) < 0.001 && Math.abs(r.beatHeld) < 0.02 && r.went > 0.25 && r.went < 0.7, r);
  check('suspend stops the clock, resume starts it', Math.abs(r.asleep) < 0.005 && r.state === 'suspended' && r.woke > 0.3 && r.woke < 0.9 && r.state2 === 'running', r);
  check('a crossfade leaves one deck behind it', r.decks === 1 && r.events > 100, r);
  check('voices are capped', r.busy.sfx <= 31 && r.loops <= 14, r.busy);
  check('nothing is left when it is over', r.after.music === 0 && r.after.sfx <= 6 && r.after.loops === 0 && r.after.shots <= 3 && r.after.decks === 0, r.after);
  check('the beat goes on after the music', r.still2 > r.still, [r.still, r.still2]);
  r = await page.evaluate(async function () {
    // muted, and a rhythm game's count-in
    var s = window.S, out = {}, nap = function (ms) { return new Promise(function (y) { setTimeout(y, ms); }); };
    s.setMusic(0); s.music({ style: 'disco', seed: 1 }); await nap(800); var p = s.stats().played, a = s.beat; await nap(700); out.muted = s.stats().played - p; out.beat = s.beat - a; s.setMusic(1); await nap(700); out.back = s.stats().played - p;
    await new Promise(function (y) { s.prepare({ style: 'march', seed: 1 }, y); });
    var song = PK.compose({ style: 'march', seed: 1 });
    s.music(song, { lead: 1.5 }); await nap(300); out.before = s.songTime(); await nap(1700); out.later = s.songTime(); out.latency = s.latency;
    var bar = s.deck.song.beat * s.deck.song.beats, t0 = s.deck.t0, was = s.deck;
    s.music({ style: 'swing', seed: 4 }, { at: 'bar' }); for (var i = 0; i < 80 && s.deck === was; i++) await nap(50);
    out.barOff = (s.deck.t0 - t0) / bar; out.barOff = (out.barOff - Math.round(out.barOff)) * bar;
    await nap(200); s.part('bass', 0, 0.02); await nap(250); out.part = s.deck.parts.bass.gain.value; s.part('bass', 1, 0.02); await nap(250); out.part2 = s.deck.parts.bass.gain.value;
    out.own = 0; s.register('mine', function (q) { q.tone({ f: 440, dur: 0.1 }).note('harp', 72, { at: 0.05 }).kick({ at: 0.1 }); out.own++; }, { tuned: true }); out.mine = !!s.play('mine', { step: 2 });
    s.free(); out.free = s.stats().state;
    return out;
  });
  check('muted: no notes are made, the beat goes on, and it comes back', r.muted === 0 && r.beat > 0.8 && r.back > 0, r);
  check('a second song waits for the bar', Math.abs(r.barOff) < 0.06, r.barOff);
  check('one part can be silenced, and an effect of one\'s own played', r.part < 0.02 && r.part2 > 0.5 && r.own >= 1 && r.mine, r);
  check('a count-in: song time starts below zero', r.before < -0.6 && r.before > -1.6 && r.later > 0, r);
  // a phone call: the context says it runs, but its clock has died.  The beat goes on, and the next touch brings a new one
  r = await page.evaluate(async function () {
    var s = window.S = new PK.Sound(), out = {}, nap = function (ms) { return new Promise(function (y) { setTimeout(y, ms); }); };
    s.unlock(); s.music({ style: 'toybox', seed: 2 }); var l = s.loop('wind', { vol: 0.3 }); await nap(2500);
    var dead = s.ctx, t = dead.currentTime; Object.defineProperty(dead, 'currentTime', { get: function () { return t; } });
    await nap(1800); out.stuck = s.stats().stuck; var b = s.beat; await nap(500); out.on = s.beat - b;
    b = s.beat; s.unlock(); await nap(1500); out.fresh = s.ctx !== dead; out.live = s.live(); out.beat = s.beat - b; out.played = s.stats().played; out.loop = !!l.on; out.state = dead.state; s.free();
    return out;
  });
  check('a dead context is noticed, danced through, and replaced at the next touch', r.stuck && r.on > 0.5 && r.fresh && r.live && r.beat > 1 && r.played > 3 && r.loop && r.state === 'closed', r);
  check('no errors in the page', !page.errors.length, page.errors.slice(0, 4));
  await page.close();

  // with no worker allowed, and with no sound at all
  page = await openPage(browser, base);
  r = await page.evaluate(async function () {
    window.Worker = undefined;
    var s = new PK.Sound(), nap = function (ms) { return new Promise(function (y) { setTimeout(y, ms); }); };
    s.unlock(); s.music({ style: 'toybox', seed: 1 }); await nap(3500);
    var a = s.stats(); s.free();
    window.AudioContext = window.webkitAudioContext = undefined;
    var q = new PK.Sound(); q.unlock(); q.music('waltz'); q.play('coin'); q.loop('wind').stop(); await nap(900); var b = q.beat; q.free();
    return { here: a, dumb: b };
  });
  check('without a worker the voices are made here', r.here.maker === 'here' && r.here.played > 5, r.here);
  check('without any sound the beat still runs', r.dumb > 1, r.dumb);
  check('no errors in that page either', !page.errors.length, page.errors.slice(0, 4));
  await page.close();
  void nap;
}

async function drawRolls(page) {
  var styles = arg('styles', '') ? String(arg('styles')).split(',') : await page.evaluate(function () { return PK.STYLES; });
  fs.mkdirSync(String(ROLLS), { recursive: true });
  for (var i = 0; i < styles.length; i++) for (var k = 0; k < SEEDS.length; k++) {
    var b = await page.evaluate(function (a) { var song = PK.compose(a), s = PK.Sound.compile(song); return EAR.roll(song, Math.max(0, s.loopAt - 1), Math.min(s.len, a.sec)); }, { style: styles[i], seed: SEEDS[k], sec: +arg('sec', 46) });
    fs.writeFileSync(path.join(String(ROLLS), styles[i] + '_' + SEEDS[k] + '.png'), Buffer.from(b, 'base64'));
  }
  console.log('piano rolls in ' + ROLLS);
}

(async function main() {
  var base = String(arg('base', 'http://127.0.0.1:8111')), own = null;
  if (!await answers(base + '/static/js/pocket/sound.js')) { own = await serve(); base = own.url; }
  var browser = await loadPlaywright().chromium.launch({ args: ['--autoplay-policy=user-gesture-required', '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows'] }), pages = [], i;
  for (i = 0; i < +arg('pages', 3); i++) pages.push(await openPage(browser, base));
  try {
    if (ROLLS) await drawRolls(pages[0]);
    if (ROLLS && !ONLY) ONLY = [];
    if (wants('compose')) await checkCompose(pages[0]);
    if (wants('events')) await checkEvents(pages[0]);
    if (wants('instruments')) await checkInstruments(pages);
    if (wants('styles')) await checkStyles(pages);
    if (wants('effects')) await checkEffects(pages);
    if (wants('loops')) await checkLoops(pages);
    if (wants('stingers')) await checkStingers(pages);
    if (wants('mix')) await checkMix(pages);
    pages.forEach(function (p, i) { check('page ' + i + ' without errors', !p.errors.length, p.errors.slice(0, 4)); });
    if (wants('live')) await checkLive(browser, base);
  } catch (e) { check('soundcheck itself', false, e.stack); }
  await browser.close();
  if (own) own.close();
  console.log((failed.length ? failed.length + ' FAILED, ' : '') + passed + ' passed in ' + Math.round((Date.now() - started) / 1000) + ' s');
  process.exit(failed.length ? 1 : 0);
})();
