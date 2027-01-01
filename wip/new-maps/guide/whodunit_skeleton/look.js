/* look.py's browser: told what to do a line at a time. */
'use strict';
var pw = require('/opt/node22/lib/node_modules/playwright'), path = require('path'), fs = require('fs');
var base = 'http://127.0.0.1:' + process.argv[2], OUT = path.resolve(process.argv[3]), errors = [], page, browser;
fs.mkdirSync(OUT, { recursive: true });
function say(o) { process.stdout.write(JSON.stringify(o) + '\n'); }
async function join() {
  browser = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  page = await (await browser.newContext({ viewport: { width: 1120, height: 630 } })).newPage();
  page.on('pageerror', function (e) { errors.push(e.message + ' ' + ((e.stack || '').split('\n')[1] || '').trim()); });
  page.on('console', function (m) { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(base + '/login');
  await page.fill('form[action="/login"] input[name=username]', 'builderman_x');
  await page.fill('form[action="/login"] input[name=password]', 'blockhaven');
  await Promise.all([page.waitForNavigation(), page.click('form[action="/login"] [type=submit]')]);
  await page.goto(base + '/whodunit');
  await page.waitForFunction(function () { var c = window.gameClient; return !!(c && c.map && c.myId && c.local && c.local.alive); }, null, { timeout: 90000 });
  await page.evaluate(function () {
    var c = window.gameClient; c.paused = false; c.mouseGrabbed = true;
    var l = document.getElementById('loading'); if (l) l.classList.add('hide');
    // (no arrival scene in front of the pictures)
    setInterval(function () { if (window.AreaIntro && AreaIntro.playing()) AreaIntro.stop(); }, 100);
    c.arena.mode.camera = function () {
      if (!window.__cam) return undefined;
      var e = window.__cam[0], t = window.__cam[1], dx = t[0] - e[0], dy = t[1] - e[1], dz = t[2] - e[2];
      return { eye: e, yaw: Math.atan2(dx, dz), pitch: Math.atan2(dy, Math.hypot(dx, dz)) };
    };
  });
}
async function act(m) {
  if (m.do === 'join') { await join(); return { ok: 1 }; }
  if (m.do === 'end') { await browser.close(); return { errors: errors }; }
  await page.evaluate(function (cam) { window.__cam = cam === 'eye' ? null : cam; window.__n = 0; var c = window.gameClient; if (!c._r) { c._r = c.render; c.render = function (dt) { c._r(dt); window.__n++; }; } }, m.cam);
  await page.waitForFunction(function () { return window.__n >= 2; }, null, { timeout: 20000 });      // (two frames from there)
  var file = path.join(OUT, m.name + '.png');
  await page.screenshot({ path: file });
  return { file: file };
}
var text = '', busy = Promise.resolve();
process.stdin.on('data', function (d) {
  text += d; var lines = text.split('\n'); text = lines.pop();
  lines.forEach(function (l) { busy = busy.then(function () { return act(JSON.parse(l)); }).then(say, function (e) { console.error(e.message); say({ errors: errors.concat(e.message) }); }); });
});
process.stdin.on('end', function () { process.exit(0); });
