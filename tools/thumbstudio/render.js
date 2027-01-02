#!/usr/bin/env node
/* The thumbnail studio: every world's card picture and every map's, shot
   offline -- the game's own sets, the game's own characters in real
   catalogue items, posed by hand and lit like key art.

     node tools/thumbstudio/render.js                       # everything, final quality
     node tools/thumbstudio/render.js --only rail_rivals    # one world (its card and maps)
     node tools/thumbstudio/render.js --only last_light:town                # one map
     node tools/thumbstudio/render.js --only last_light:town --preview      # quick and rough
     node tools/thumbstudio/render.js --only rail_rivals:card,last_light:town
     node tools/thumbstudio/render.js --probe               # list each set's stand-ins
     node tools/thumbstudio/render.js --no-pack             # leave static/img/thumbs alone

   It exports the items and the world list (export_items.py), serves the
   repository to a headless Chromium (software WebGL2, so no GPU and no game
   server), has studio.html build and render each shot with the key art's
   renderer (image_out_mat/studio.js), writes the PNGs to
   tools/thumbstudio/out/<world>/<shot>.png and then packs what it rendered
   into the site's pictures (pack.py): static/img/thumbs/<world>/card.webp,
   card-640.webp, <map>.webp and, for a whole world, the join shuffle's reel
   sheet.  A --preview or a --debug picture is only ever a look: it goes to
   out/<world>/<shot>.preview.png and is never packed. */
'use strict';
var path = require('path');
var fs = require('fs');
var http = require('http');
var cp = require('child_process');

var HERE = __dirname;
var ROOT = path.resolve(HERE, '..', '..');
var OUT = path.join(HERE, 'out');

function arg(name, fallback) {
  var i = process.argv.indexOf('--' + name);
  if (i < 0) return fallback;
  var v = process.argv[i + 1];
  return v && v.indexOf('--') !== 0 ? v : true;
}
var PREVIEW = !!arg('preview', false);
var PROBE = !!arg('probe', false);
var ONLY = arg('only', '');
var JOBS = parseInt(arg('jobs', '2'), 10);
var DEBUG = arg('debug', '');
var DRAFT = PREVIEW || !!DEBUG;

// ------------------------------------------------------------ a file server
var TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json',
              '.png': 'image/png', '.webp': 'image/webp', '.css': 'text/css', '.svg': 'image/svg+xml' };
function serve() {
  return new Promise(function (resolve) {
    var server = http.createServer(function (req, res) {
      var url = decodeURIComponent(req.url.split('?')[0]);
      var file = path.resolve(ROOT, '.' + url);
      if (file.indexOf(ROOT) !== 0 || !fs.existsSync(file) || fs.statSync(file).isDirectory()) {
        res.writeHead(404); res.end(); return;
      }
      res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
      fs.createReadStream(file).pipe(res);
    });
    server.listen(0, '127.0.0.1', function () { resolve(server); });
  });
}

function loadPlaywright() {
  var tries = ['playwright', '/opt/node-tools/node_modules/playwright', '/opt/node22/lib/node_modules/playwright'];
  for (var i = 0; i < tries.length; i++) {
    try { return require(tries[i]); } catch (e) { /* next */ }
  }
  throw new Error('playwright is not installed');
}

function shotList() {
  var text = fs.readFileSync(path.join(HERE, 'build', 'worlds.js'), 'utf8');
  var worlds = JSON.parse(text.slice(text.indexOf('['), text.lastIndexOf(']') + 1));
  var list = [];
  worlds.forEach(function (w) {
    list.push({ world: w.id, shot: 'card' });
    w.maps.forEach(function (m) { list.push({ world: w.id, shot: m.id }); });
  });
  if (ONLY) {
    var want = String(ONLY).split(',');
    want.forEach(function (x) {
      if (list.some(function (s) { return x === s.world || x === s.world + ':' + s.shot; })) return;
      var world = worlds.filter(function (w) { return w.id === x.split(':')[0]; })[0];
      console.error('no such shot: ' + x + (world
        ? ' (' + world.id + ' has card, ' + world.maps.map(function (m) { return m.id; }).join(', ') +
          ' -- a new map is listed once app/models/areas/' + world.id + '/<map>.py is written)'
        : ' (say world or world:map, the worlds being ' + worlds.map(function (w) { return w.id; }).join(', ') + ')'));
      process.exit(2);
    });
    list = list.filter(function (s) {
      return want.some(function (x) { return x === s.world || x === s.world + ':' + s.shot; });
    });
  }
  return list;
}

/* What to pack: every world, the worlds asked for whole, the single shots
   that came out (pack.py leaves the reel sheet alone for those). */
function packList(done) {
  if (!ONLY) return [];
  return String(ONLY).split(',').filter(function (x) {
    return x.indexOf(':') < 0 || done.indexOf(x) >= 0;
  });
}

(async function main() {
  cp.execFileSync('python3', [path.join(HERE, 'export_items.py')], { stdio: 'inherit' });
  var shots = shotList();
  var server = await serve();
  var base = 'http://127.0.0.1:' + server.address().port;
  var pw = loadPlaywright();
  var browser = await pw.chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
           '--ignore-gpu-blocklist', '--js-flags=--max-old-space-size=8192']
  });
  var report = [], done = [], failed = [];
  var queue = shots.slice();
  var started = Date.now();
  async function worker(n) {
    var page = await browser.newPage({ viewport: { width: 800, height: 600 } });
    page.on('console', function (msg) { if (msg.type() === 'error' || /^!/.test(msg.text())) console.log('[page ' + n + '] ' + msg.text()); });
    page.on('pageerror', function (err) { console.error('[page error ' + n + '] ' + err.message); });
    await page.goto(base + '/tools/thumbstudio/studio.html', { waitUntil: 'load' });
    await page.waitForFunction(function () { return !!(window.Shoot && window.Shoot.ready); });
    while (queue.length) {
      var s = queue.shift();
      var t0 = Date.now();
      try {
        if (PROBE) {
          var info = await page.evaluate(function (q) { return window.Shoot.probe(q.world, q.shot); }, s);
          report.push(info);
          console.log(s.world + ':' + s.shot + ' ' + JSON.stringify(info.summary));
          continue;
        }
        var res = await page.evaluate(function (q) { return window.Shoot.render(q.world, q.shot, q.opts); },
                                      { world: s.world, shot: s.shot, opts: { preview: PREVIEW, debug: DEBUG, full: !!arg('full', false), ss: arg('ss', '') ? parseFloat(arg('ss', '1')) : 0 } });
        var dir = path.join(OUT, s.world);
        fs.mkdirSync(dir, { recursive: true });
        var file = path.join(dir, s.shot + (DRAFT ? '.preview.png' : '.png'));
        fs.writeFileSync(file, Buffer.from(res.png.replace(/^data:image\/png;base64,/, ''), 'base64'));
        console.log(s.world + ':' + s.shot + ' -> ' + path.relative(ROOT, file) + ' (' + res.width + 'x' + res.height +
                    ', ' + Math.round((Date.now() - t0) / 1000) + ' s)' + (res.note ? ' ' + res.note : ''));
        done.push(s.world + ':' + s.shot);
      } catch (err) {
        failed.push(s.world + ':' + s.shot);
        console.error('FAILED ' + s.world + ':' + s.shot + ': ' + (err && err.message || err));
        // a fresh page for the next one (a lost WebGL context does not come back)
        await page.close().catch(function () {});
        page = await browser.newPage({ viewport: { width: 800, height: 600 } });
        page.on('pageerror', function (e) { console.error('[page error ' + n + '] ' + e.message); });
        await page.goto(base + '/tools/thumbstudio/studio.html', { waitUntil: 'load' });
        await page.waitForFunction(function () { return !!(window.Shoot && window.Shoot.ready); });
      }
    }
    await page.close();
  }
  var workers = [];
  for (var j = 0; j < Math.max(1, Math.min(JOBS, shots.length)); j++) workers.push(worker(j));
  await Promise.all(workers);
  await browser.close();
  server.close();
  if (PROBE) {
    fs.mkdirSync(OUT, { recursive: true });
    fs.writeFileSync(path.join(OUT, 'probe.json'), JSON.stringify(report, null, 1));
    console.log('probe -> ' + path.relative(ROOT, path.join(OUT, 'probe.json')));
    return;
  }
  console.log('rendered ' + done.length + (done.length === 1 ? ' shot in ' : ' shots in ') +
              Math.round((Date.now() - started) / 1000) + ' s');
  if (!DRAFT && !arg('no-pack', false) && done.length) {
    cp.execFileSync('python3', [path.join(HERE, 'pack.py')].concat(packList(done)), { stdio: 'inherit' });
  }
  if (failed.length) {
    console.error('failed: ' + failed.join(', '));
    process.exitCode = 1;
  }
})().catch(function (err) { console.error(err); process.exit(1); });
