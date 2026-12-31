#!/usr/bin/env node
/* The browser half of tools/roundshots.py: the Game View's own page, its
   clock and its connection worked from here, given a recorded round and
   photographed.  A job is JSON: {html, messages: [[ms, text], ...], due (ms),
   shots, every (ms), look: [yaw, pitch] or null, cams: [[eye, target], ...],
   centre, name}. */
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
var TYPES = { '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.webp': 'image/webp' };

/* Run in the page before anything of its own: time, frames, timers and the
   socket are ours. */
function rigged() {
  var T = 0, timers = [], next = 1, frames = [];
  performance.now = function () { return T; };
  var RealDate = Date, base = 1.8e12;
  Date.now = function () { return base + T; };
  window.requestAnimationFrame = function (cb) { frames.push(cb); return frames.length; };
  window.setTimeout = function (fn, ms) { timers.push({ id: next, at: T + (ms || 0), fn: fn }); return next++; };
  window.setInterval = function (fn, ms) { timers.push({ id: next, at: T + (ms || 0), fn: fn, every: Math.max(20, ms || 0) }); return next++; };
  window.clearTimeout = window.clearInterval = function (id) { timers = timers.filter(function (t) { return t.id !== id; }); };
  window.fetch = function (url) {
    var body = String(url).indexOf('/api/game/join') >= 0 ? { ok: true, ws: '/ws' } : { ok: false };
    return Promise.resolve({ ok: true, json: function () { return Promise.resolve(body); }, text: function () { return Promise.resolve(''); } });
  };
  window.WebSocket = function () { this.readyState = 1; window.__socket = this; };
  window.WebSocket.prototype.send = function () {};
  window.WebSocket.prototype.close = function () {};
  /* Time goes on to ``to`` in steps of ``step`` ms, the messages that fall due
     delivered on the way; ``draw`` frames too, or just the news. */
  window.__play = function (messages, to, step, draw) {
    while (T < to) {
      T = Math.min(to, T + step);
      timers.slice().forEach(function (t) {
        if (t.at > T) return;
        if (t.every) t.at = T + t.every;
        else timers = timers.filter(function (o) { return o !== t; });
        try { t.fn(); } catch (e) { console.error('timer: ' + e.message); }
      });
      while (messages.length && messages[0][0] <= T) window.__socket.onmessage({ data: messages.shift()[1] });
      if (draw) frames.splice(0).forEach(function (f) { f(T); });
    }
  };
}

(async function main() {
  var job = JSON.parse(fs.readFileSync(arg('job'), 'utf8'));
  var out = arg('out', process.cwd());
  fs.mkdirSync(out, { recursive: true });
  var browser = await loadPlaywright().chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
  });
  var page = await (await browser.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
  var wrong = 0;
  page.on('pageerror', function (err) { wrong++; console.error('[page]', err.message); });
  page.on('console', function (msg) { if (msg.type() === 'error') { wrong++; console.error('[page]', msg.text()); } });
  await page.route('**/*', function (route) {
    var url = new URL(route.request().url());
    if (url.pathname === '/play') { route.fulfill({ contentType: 'text/html', body: job.html }); return; }
    var file = path.join(ROOT, decodeURIComponent(url.pathname));
    if (url.pathname.indexOf('/static/') !== 0 || !fs.existsSync(file)) { route.fulfill({ status: 204, body: '' }); return; }
    route.fulfill({ contentType: TYPES[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) });
  });
  await page.addInitScript(rigged);
  await page.goto('http://round.test/play', { waitUntil: 'load' });
  await page.waitForFunction(function () { return window.gameClient && window.__socket; }, null, { polling: 50 });
  await page.evaluate(function (args) {
    window.__news = args[0];
    window.__socket.onopen();
    // the news up to a couple of seconds before, then real frames
    window.__play(window.__news, args[1] - 2500, 50, false);
    var c = window.gameClient;
    c.paused = false;
    var loading = document.getElementById('loading');
    if (loading) loading.classList.add('hide');
    c.enterFullscreen = function () {};
    document.querySelectorAll('.overlay, #click-to-play, #focus-note').forEach(function (el) { el.style.display = 'none'; });
    if (args[2]) { c.local.yaw = args[2][0]; c.local.pitch = args[2][1] || 0; }
  }, [job.messages, job.due, job.look]);
  for (var s = 0; s < (job.shots || 1); s++) {
    await page.evaluate(function (to) { window.__play(window.__news, to, 1000 / 20, true); }, job.due + s * job.every);
    var cams = job.cams.length ? job.cams : [null];
    for (var k = 0; k < cams.length; k++) {
      await page.evaluate(function (cam) {
        var c = window.gameClient;
        if (cam) {
          var d = [cam[1][0] - cam[0][0], cam[1][1] - cam[0][1], cam[1][2] - cam[0][2]];
          c.cameraPosition = function () {
            return { eye: cam[0].slice(), yaw: Math.atan2(d[0], d[2]), pitch: Math.atan2(d[1], Math.hypot(d[0], d[2])) };
          };
        } else { delete c.cameraPosition; }
        window.__play(window.__news, performance.now() + 1, 1, true);
      }, cams[k]);
      // the page's own fades and slides run in real time: let them finish,
      // then the frame again
      await page.waitForTimeout(k || s ? 120 : 900);
      await page.evaluate(function () { window.__play(window.__news, performance.now() + 1, 1, true); });
      var file = path.join(out, job.name + (job.shots > 1 ? '_' + s : '') + (cams[k] ? '_cam' + k : '') + '.png');
      await page.screenshot({ path: file });
      console.log(file);
    }
  }
  await browser.close();
  if (wrong) { console.error(wrong + ' error(s) on the page'); process.exit(1); }
})().catch(function (err) { console.error(err); process.exit(1); });
