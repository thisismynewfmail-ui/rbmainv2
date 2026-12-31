#!/usr/bin/env node
/* The browser half of tools/propcheck.py: the Game View, with a recorded
   round to play.

     node tools/propcheck.js --job job.json --out dir

   The page is the site's own (rendered by propcheck.py, every script and
   stylesheet read from static/), but nothing behind it is real: its socket
   is a tape of what the server sent one player, and its clock -- frames,
   timers, performance.now, Date.now -- is wound along the tape as fast as
   the machine can manage.  Every tape is played on a page of its own.  The
   last line printed is the report. */
'use strict';

var fs = require('fs');
var path = require('path');

function arg(name, fallback) {
  var i = process.argv.indexOf('--' + name);
  return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : fallback;
}
function loadPlaywright() {
  var tries = ['playwright', '/opt/node22/lib/node_modules/playwright'];
  for (var i = 0; i < tries.length; i++) {
    try { return require(tries[i]); } catch (e) { /* next */ }
  }
  throw new Error('playwright is not installed');
}

var ROOT = path.resolve(__dirname, '..');
var TYPES = { '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml',
              '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.mp3': 'audio/mpeg' };

/* Runs in the page before anything of its own does. */
function wind() {
  var S = window.__sim = { t: 1000, log: [], at: 0, raf: [], timers: [], seq: 1, ws: null, draw: false, errors: [], frames: 0 };
  var epoch = 1700000000000;
  Object.defineProperty(Performance.prototype, 'now', { value: function () { return S.t * 1000; }, configurable: true });
  Date.now = function () { return epoch + S.t * 1000; };
  window.requestAnimationFrame = function (fn) { S.raf.push([++S.seq, fn]); return S.seq; };
  window.cancelAnimationFrame = function (id) { S.raf = S.raf.filter(function (r) { return r[0] !== id; }); };
  function timer(fn, ms, every) {
    if (typeof fn !== 'function') return 0;
    var more = Array.prototype.slice.call(arguments, 3);
    S.timers.push({ id: ++S.seq, at: S.t + Math.max(0, ms || 0) / 1000, fn: fn, args: more, every: every ? Math.max(0.01, ms / 1000) : 0 });
    return S.seq;
  }
  window.setTimeout = function (fn, ms) { return timer.apply(null, [fn, ms, false].concat(Array.prototype.slice.call(arguments, 2))); };
  window.setInterval = function (fn, ms) { return timer.apply(null, [fn, ms, true].concat(Array.prototype.slice.call(arguments, 2))); };
  window.clearTimeout = window.clearInterval = function (id) { S.timers = S.timers.filter(function (x) { return x.id !== id; }); };
  function Socket() {
    var me = this;
    this.readyState = 1;
    S.ws = this;
    Promise.resolve().then(function () { if (me.onopen) me.onopen({}); });
  }
  Socket.prototype.send = function () {};
  Socket.prototype.close = function () {};
  Socket.OPEN = 1;
  window.WebSocket = Socket;
  // the pictures nobody looks at are not worth drawing
  ['WebGL2RenderingContext', 'WebGLRenderingContext'].forEach(function (name) {
    var P = window[name] && window[name].prototype;
    if (!P) return;
    ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced'].forEach(function (fn) {
      var real = P[fn];
      if (real) P[fn] = function () { if (S.draw) return real.apply(this, arguments); };
    });
  });
  S.guard = function (what, fn) {
    try { fn(); } catch (e) {
      var where = String(e.stack || '').split('\n').filter(function (l) { return /static\/js\//.test(l); })[0] || '';
      where = (where.match(/static\/js\/([^?)]+)[^:]*:(\d+)/) || []).slice(1).join(':');
      var said = e.message + (where ? ' (' + where + ')' : '');
      if (!S.errors.some(function (x) { return x.indexOf(said) >= 0; }) && S.errors.length < 40) S.errors.push(what + ': ' + said);
    }
  };
  S.step = function (dt) {
    S.t += dt;
    var due = S.timers.filter(function (x) { return x.at <= S.t; });
    due.forEach(function (x) {
      if (x.every) x.at = S.t + x.every;
      else S.timers = S.timers.filter(function (y) { return y !== x; });
      S.guard('a timer', function () { x.fn.apply(null, x.args); });
    });
    while (S.at < S.log.length && S.log[S.at][0] <= S.t) {
      var entry = S.log[S.at++], msg = JSON.parse(entry[1]);
      if (msg.t.charAt(0) === '@') { S.guard('the tape', function () { S.noted(msg, entry[0]); }); continue; }
      S.guard(S.when() + ' ' + msg.t + (msg.k && typeof msg.k === 'string' ? '/' + msg.k + (msg.phase ? '/' + msg.phase : '') : ''),
              function () { S.ws.onmessage({ data: entry[1] }); });
      S.said(msg);
    }
    var frames = S.raf;
    S.raf = [];
    frames.forEach(function (r) { S.guard(S.when() + ' a frame', function () { r[1](S.t * 1000); }); });
    S.frames++;
  };
  S.when = function () { return (S.t - S.live).toFixed(1) + 's'; };
  S.live = 0;
  S.noted = S.said = function () {};
}

/* ... and once the client is up. */
function watch(args) {
  var S = window.__sim, C = window.gameClient, place = args.place;
  S.log = args.log;
  S.at = 0;
  // (the page has been up for no time at all, whenever its tape begins)
  var from = args.log[0][0] - 0.05, ahead = from - S.t;
  S.t = from;
  S.timers.forEach(function (x) { x.at += ahead; });
  C.net.lastHeard = C.lastFrame = S.t * 1000;
  S.live = args.live;
  var R = S.report = { hud: [], banners: [], toasts: [], prompts: [], sounds: {}, heard: {}, odd_speed: [], odd_gravity: [],
                       twist_parts: 0, twist_ms: 0, joined: false };
  function text(html) {
    var d = document.createElement('div');
    d.innerHTML = String(html == null ? '' : html);
    return d.textContent.replace(/\s+/g, ' ').trim();
  }
  function keep(list, line) {
    line = text(line).replace(/\d+(\.\d+)?/g, '#');
    if (line && R[list].indexOf(line) < 0 && R[list].length < 30) R[list].push(line);
  }
  var toast = C.hud.toast;
  C.hud.toast = function (html) { keep('toasts', html); return toast.apply(this, arguments); };
  var prompt = C.hud.setPrompt;
  C.hud.setPrompt = function (html) { if (html) keep('prompts', html); return prompt.apply(this, arguments); };
  var banner = C.arena.banner;
  C.arena.banner = function (title, sub) { keep('banners', title + (sub ? ' -- ' + sub : '')); return banner.apply(this, arguments); };
  var play = C.audio.play;
  C.audio.play = function (name) { R.sounds[name] = (R.sounds[name] || 0) + 1; return play.apply(this, arguments); };
  // what the twist's own drawing costs
  var spec = window.PropPanic ? PropPanic.get(place) : null, counting = null, raw = C.renderer.pushRaw;
  C.renderer.pushRaw = function () { if (counting) counting.n++; return raw.apply(this, arguments); };
  if (spec) {
    ['draw', 'mark'].forEach(function (name) {
      var real = spec[name];
      if (!real) return;
      spec[name] = function () {
        var outer = counting, mine = { n: 0 }, began = S.clock();
        counting = mine;
        try { return real.apply(this, arguments); } finally {
          counting = outer;
          R.twist_parts = Math.max(R.twist_parts, mine.n);
          S.spent = S.spent || [];
          S.spent.push(S.clock() - began);
        }
      };
    });
  }
  var bad = {};
  function compare(what, server, here, t) {
    here = here === undefined ? 1 : here;
    if (Math.abs(server - here) <= 0.04 * Math.max(1, Math.abs(server))) { bad[what] = null; return; }
    var b = bad[what] = bad[what] || { since: t, told: false };
    if (!b.told && t - b.since > 1.3) {
      b.told = true;
      R['odd_' + what].push([+(t - S.live).toFixed(1), server, +(+here).toFixed(3)]);
    }
  }
  S.noted = function (msg, t) {
    if (msg.t === '@look') { C.local.yaw = msg.yaw; C.local.pitch = msg.pitch; } else if (msg.t === '@server') {
      compare('speed', msg.speed, C.arena.call('moveScale'), t);
      compare('gravity', msg.gravity, C.arena.call('gravityScale'), t);
    } else if (msg.t === '@fire') {
      var item = (C.avatar.hotbar || [])[msg.slot], stats = item && item.data && item.data.stats;
      if (stats) C.arena.localFire(stats, [C.local.pos[0], C.local.pos[1] + 4.8, C.local.pos[2]], msg.d);
      else throw new Error('the tool in slot ' + (msg.slot + 1) + ' never reached the client');
    }
  };
  var phase = 'idle';
  S.said = function (msg) {
    if (msg.t === 'ppx') {
      if (msg.k !== 'tw') R.heard[msg.k] = 1;
      else phase = msg.phase === 'off' ? 'idle' : msg.phase;
      if (msg.k === 'reveal') S.given = { id: msg.id, t: S.t, why: msg.why };
    }
    if (msg.t === 'state' && msg.s && msg.s.pp && msg.s.pp.twist) {
      phase = msg.s.pp.twist.phase || phase;
      var sub = document.querySelector('#objective .ar-sub');
      if (sub && sub.textContent) keep('hud', '[' + phase + '] ' + sub.textContent);
    }
  };
}

(async function main() {
  var job = JSON.parse(fs.readFileSync(arg('job'), 'utf8'));
  var out = arg('out', process.cwd());
  fs.mkdirSync(out, { recursive: true });
  var pw = loadPlaywright();
  var browser = await pw.chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
  });
  if (job.sheet) { await kinds(browser, job, out); await browser.close(); return; }
  var W = job.shots ? 1280 : 480, H = job.shots ? 720 : 270;
  var context = await browser.newContext({ viewport: { width: W, height: H } });
  var report = { people: {}, silent: [], sounds: [], heard: [], messages: [], built_in: [], has_spec: false, files: [] };
  var known = new Set();
  var scripts = fs.readdirSync(path.join(ROOT, 'static/js/engine')).map(function (f) { return 'static/js/engine/' + f; })
    .concat((job.html.match(/\/static\/js\/[^"?]+/g) || []).map(function (f) { return f.slice(1); }));
  scripts.filter(function (f, i) { return /\.js$/.test(f) && scripts.indexOf(f) === i; }).forEach(function (f) {
    var text = fs.readFileSync(path.join(ROOT, f), 'utf8'), m, re;
    if (/engine\/audio\.js$/.test(f)) { re = /case '([a-z0-9_]+)'/g; while ((m = re.exec(text))) known.add(m[1]); }
    // (some register theirs from a table, so any quoted name in a script
    // that registers sounds will do)
    if (/\.register\(/.test(text)) { re = /['"]?\b([a-z]+_[a-z0-9_]+)['"]?\s*[:,]/g; while ((m = re.exec(text))) known.add(m[1]); }
  });
  var plugin = fs.readFileSync(path.join(ROOT, 'static/js/worlds/prop_panic.js'), 'utf8').match(/k === '([a-z_]+)'/g) || [];
  report.built_in = plugin.map(function (s) { return s.replace(/^k === '|'$/g, ''); });

  var phases = job.moments, first = {};
  phases.forEach(function (m) { if (first[m[1]] === undefined) first[m[1]] = m[0]; });
  // slowly round what matters, quickly through the rest
  function fine(t) {
    if (t < job.live_at + 1 && t > job.live_at - 1) return true;
    for (var i = 0; i < phases.length; i++) {
      var end = phases[i + 1] ? phases[i + 1][0] : job.end;
      if (phases[i][1] !== 'idle' && t > phases[i][0] - 1.5 && t < end + 2.5) return true;
    }
    return !phases.length;
  }

  for (var i = 0; i < job.tapes.length; i++) {
    var tape = job.tapes[i], errors = [];
    var page = await context.newPage();
    page.on('pageerror', function (err) { errors.push(err.message); });
    await page.route('**/*', function (route) {
      var url = new URL(route.request().url());
      if (url.pathname === '/') return route.fulfill({ contentType: 'text/html', body: job.html });
      if (url.pathname === '/api/game/join') return route.fulfill({ contentType: 'application/json', body: '{"ok":true,"ws":"/ws"}' });
      var file = path.join(ROOT, url.pathname);
      if (url.pathname.indexOf('/static/') === 0 && file.indexOf(path.join(ROOT, 'static')) === 0 && fs.existsSync(file)) {
        return route.fulfill({ contentType: TYPES[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) });
      }
      return route.fulfill({ status: 404, body: '' });
    });
    await page.addInitScript('window.__clock = (function (p) { var f = p.now.bind(p); return function () { return f(); }; })(performance);');
    await page.addInitScript(wind);
    await page.goto('http://blockhaven.test/', { waitUntil: 'load' });
    await page.waitForFunction('window.gameClient && window.__sim.ws && gameClient.net.connected', null, { timeout: 60000, polling: 100 });
    await page.evaluate(function () { __sim.clock = function () { return __real(); }; window.__real = window.__clock; });
    await page.evaluate(watch, { log: tape.log, place: job.place, live: job.live_at });
    var info = await page.evaluate(function (place) {
      var spec = window.PropPanic ? PropPanic.get(place) : null;
      return { has: !!spec, messages: spec && spec.messages ? Object.keys(spec.messages) : [], stale: spec ? null : '' };
    }, job.place);
    report.has_spec = report.has_spec || info.has;
    if (info.messages.length) report.messages = info.messages;

    // the pictures wanted, by when
    var stops = [];
    if (job.shots) {
      if (tape.who !== 'late') {
        stops.push([job.live_at - 5, 'hiding']);
        if (first.warn) stops.push([first.warn + 1.3, 'warn']);
        if (first.on) { stops.push([first.on + 0.7, 'on']); stops.push([first.on + 3.2, 'on_later']); }
        if (!first.on) { stops.push([job.live_at + 20, 'later']); }
      } else stops.push([tape.log[0][0] + 2.2, 'joined']);
      if (tape.who === 'hider' && first.on) stops.push([first.on + 4.0, 'given_away']);
      if (tape.who === 'seeker') stops.push([null, 'close']);
    }
    var timed = stops.filter(function (s) { return s[0] !== null && s[0] < job.end; }).sort(function (a, b) { return a[0] - b[0]; });
    var close = stops.some(function (s) { return s[0] === null; }), closes = 0;
    var t = tape.log[0][0] - 0.05;
    while (t < job.end) {
      var isFine = fine(t), until = t + (isFine ? 0.5 : 1.0);
      var next = timed.length ? timed[0] : null;
      if (next && next[0] <= until) until = Math.max(t + 0.01, next[0]);
      var given = await page.evaluate(function (a) {
        var S = window.__sim, guard = 0;
        while (S.t < a.until - 1e-6 && guard++ < 400) S.step(Math.min(a.dt, a.until - S.t + 1e-6));
        var g = S.given && S.t - S.given.t < 1.6 && String(S.given.id) !== String(gameClient.myId) ? S.given : null;
        return g ? g.why : '';
      }, { until: until, dt: isFine ? job.step : 0.25 });
      t = until;
      if (next && t >= next[0] - 1e-6) {
        timed.shift();
        report.files.push(await shoot(page, tape.who + '_' + next[1], job.at, false));
      } else if (close && given && closes < 3 && given.indexOf(job.place) === 0) {
        closes++;
        report.files.push(await shoot(page, 'seeker_close_' + closes, null, true));
      }
    }
    var r = await page.evaluate(function () {
      var S = window.__sim, R = S.report;
      // ... and the server moves on (to the same map again, as it happens)
      S.guard('the server moving on', function () { gameClient.arena.swapMap(gameClient.map); });
      for (var i = 0; i < 5; i++) S.step(0.05);
      R.errors = S.errors;
      var spent = (S.spent || []).sort(function (a, b) { return a - b; });
      R.twist_ms = spent.length ? +spent[Math.floor(spent.length * 0.95)].toFixed(2) : 0;
      return R;
    });
    r.errors = r.errors.concat(errors);
    Object.keys(r.sounds).forEach(function (name) {
      if (report.sounds.indexOf(name) < 0) report.sounds.push(name);
      if (!known.has(name) && report.silent.indexOf(name) < 0) report.silent.push(name);
    });
    Object.keys(r.heard).forEach(function (k) { if (report.heard.indexOf(k) < 0) report.heard.push(k); });
    report.people[tape.who] = r;
    await page.close();
  }

  /* One picture: the page as it stands (``at``: from somewhere else;
     ``near``: from beside whoever was just given away). */
  async function shoot(page, name, at, near) {
    await page.evaluate(function (a) {
      var S = window.__sim, C = window.gameClient, own = null;
      if (a.near) {
        var p = C.players[S.given.id];
        if (p) {
          var mid = [p.pos[0], p.pos[1] + 2, p.pos[2]], best = null;
          for (var i = 0; i < 16; i++) {
            var an = i * Math.PI / 8, d = [Math.cos(an) * 0.93, 0.37, Math.sin(an) * 0.93];
            var free = C.physics.rayDistance([mid[0], mid[1] + 1.5, mid[2]], d, 13);
            if (!best || free > best.free) best = { free: free, d: d };
          }
          var far = Math.max(3, Math.min(11, best.free - 1));
          a.at = [[mid[0] + best.d[0] * far, mid[1] + 1.5 + best.d[1] * far, mid[2] + best.d[2] * far], mid, 60];
        }
      }
      if (a.at) {
        var e = a.at[0], g = a.at[1], dx = g[0] - e[0], dy = g[1] - e[1], dz = g[2] - e[2];
        C.cameraPosition = function () { return { eye: e.slice(), yaw: Math.atan2(dx, dz), pitch: Math.atan2(dy, Math.hypot(dx, dz)) }; };
        own = true;
      }
      S.draw = true;
      S.step(1 / 30);
      if (own) S.free = true;
    }, { at: at, near: near });
    var file = name + '.png';
    await page.screenshot({ path: path.join(out, file) });
    await page.evaluate(function () {
      window.__sim.draw = false;
      if (window.__sim.free) { delete gameClient.cameraPosition; window.__sim.free = false; }
    });
    return file;
  }
  await browser.close();
  console.log(JSON.stringify(report));
})().catch(function (err) { console.error(err); process.exit(1); });

/* The place's own disguises, one to a cell: three quarters on, in the box
   that is their size. */
async function kinds(browser, job, out) {
  var page = await (await browser.newContext({ viewport: { width: 1280, height: 800 } })).newPage();
  page.on('pageerror', function (err) { console.log('  threw: ' + err.message); });
  await page.setContent('<html><body style="margin:0;background:#20242c;color:#e8ecf4;font:13px sans-serif">' +
                        '<canvas id="c" width="300" height="260" style="position:absolute;left:-400px"></canvas>' +
                        '<div id="grid" style="display:flex;flex-wrap:wrap;gap:8px;padding:8px"></div></body></html>');
  var scripts = ['engine/gl.js', 'engine/geometry.js', 'engine/shapes.js', 'engine/textures.js', 'engine/renderer.js',
                 'engine/avatar.js', 'engine/audio.js', 'ui/thumbs.js', 'game/physics.js', 'game/rigs.js', 'game/fauna.js',
                 'game/mannequin.js', 'game/area_intro.js', 'game/arena.js', 'worlds/prop_panic_rigs.js',
                 'worlds/prop_panic.js'].map(function (f) { return 'static/js/' + f; });
  var own = arg('world-script', '');
  if (own) scripts.push(own.replace(/^\//, ''));
  for (var i = 0; i < scripts.length; i++) {
    if (fs.existsSync(path.join(ROOT, scripts[i]))) await page.addScriptTag({ path: path.join(ROOT, scripts[i]) });
  }
  await page.evaluate(function (list) {
    var canvas = document.getElementById('c'), r = new Renderer(canvas, { antialias: true, preserveDrawingBuffer: true });
    r.setSky({ top: '#8ab0d8', horizon: '#dfe8f0', sun: [0.4, 0.7, 0.5], clouds: 0, tint: '#ffffff' });
    r.setAmbient('#b8b8c0');
    r.buildStatic([]);
    r.far = 400;
    list.forEach(function (k) {
      [0.65, 0.65 + Math.PI].forEach(function (turn, side) {
        var big = Math.max(k.size[0], k.size[1], k.size[2]), mid = [0, k.size[1] / 2, 0], d = big * 2.0 + 0.8;
        var eye = [Math.sin(turn) * d, k.size[1] / 2 + d * 0.42, Math.cos(turn) * d];
        r.resize(300, 260);
        r.beginFrame(0.03);
        r.setCameraMatrix(eye, mid, 42);
        r.pushRaw('box', 0, -0.06, 0, 0, 0, 0, big * 3, 0.1, big * 3, [0.62, 0.66, 0.6], 1, 0, 0, 0, null);
        // (faces +z: the bright bar on the floor is its front)
        r.pushRaw('box', 0, 0.0, k.size[2] / 2 + 0.35, 0, 0, 0, k.size[0], 0.02, 0.12, [1, 0.8, 0.2], 1, 0, 2, 0.4, null);
        k.parts.forEach(function (p) {
          var quarter = (p.turn || 0) * Math.PI / 2;
          r.push({ t: p.t, p: p.p, s: p.s, c: p.c, r: quarter ? [0, quarter, 0] : (p.r || [0, 0, 0]), m: p.m, dec: p.dec, dw: p.dw, a: p.a });
        });
        [-1, 1].forEach(function (sx) {
          [-1, 1].forEach(function (sz) {
            r.pushRaw('box', sx * k.size[0] / 2, k.size[1] / 2, sz * k.size[2] / 2, 0, 0, 0, 0.03, k.size[1], 0.03, [1, 0.3, 0.3], 1, 0, 2, 0.6, null);
          });
        });
        r.render();
        var cell = document.createElement('div');
        var img = document.createElement('img');
        img.src = canvas.toDataURL();
        img.width = 300;
        cell.appendChild(img);
        var label = document.createElement('div');
        label.textContent = (side ? '(from behind)' : k.key + ' -- ' + k.name + ', ' + k.size.join(' x '));
        cell.appendChild(label);
        document.getElementById('grid').appendChild(cell);
      });
    });
  }, job.sheet);
  await page.waitForTimeout(200);
  var file = path.join(out, 'kinds.png');
  await page.screenshot({ path: file, fullPage: true });
  console.log('  ' + file);
}
