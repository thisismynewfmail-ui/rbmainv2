#!/usr/bin/env node
/* Render the key art.

     node image_out_mat/render.js                       # final 1920x1080 PNG
     node image_out_mat/render.js --preview             # quick look, fewer samples
     node image_out_mat/render.js --out /tmp/shot.png   # somewhere else

   Exports the catalogue items the scene uses (export_items.py), opens
   scene.html from disk in headless Chromium (software WebGL2, so it needs
   no GPU and no server), lets studio.js render it and writes the PNG. */
'use strict';
var path = require('path');
var fs = require('fs');
var cp = require('child_process');

var HERE = __dirname;
function arg(name, fallback) {
  var i = process.argv.indexOf('--' + name);
  if (i < 0) return fallback;
  var v = process.argv[i + 1];
  return v && v.indexOf('--') !== 0 ? v : true;
}
var PREVIEW = !!arg('preview', false);
var OUT = arg('out', path.join(HERE, 'blockhaven_friends_and_pets_1920x1080.png'));
var OPTS = {
  preview: PREVIEW,
  width: parseInt(arg('width', '1920'), 10),
  height: parseInt(arg('height', '1080'), 10),
  supersample: parseFloat(arg('ss', PREVIEW ? '1' : '2')),
  quality: PREVIEW ? 0.35 : 1,
  debug: arg('debug', '') || ''
};

function loadPlaywright() {
  var tries = ['playwright', '/opt/node-tools/node_modules/playwright',
               '/opt/node22/lib/node_modules/playwright'];
  for (var i = 0; i < tries.length; i++) {
    try { return require(tries[i]); } catch (e) { /* next */ }
  }
  throw new Error('playwright is not installed');
}

(async function main() {
  cp.execFileSync('python3', [path.join(HERE, 'export_items.py')], { stdio: 'inherit' });
  var pw = loadPlaywright();
  var browser = await pw.chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
           '--ignore-gpu-blocklist', '--allow-file-access-from-files',
           '--js-flags=--max-old-space-size=8192']
  });
  var page = await browser.newPage({ viewport: { width: 800, height: 600 } });
  page.on('console', function (msg) { console.log('[page] ' + msg.text()); });
  page.on('pageerror', function (err) { console.error('[page error] ' + err.message); });
  await page.goto('file://' + path.join(HERE, 'scene.html'), { waitUntil: 'load' });
  await page.waitForFunction(function () { return !!window.renderScene; });
  var started = Date.now();
  var result = await page.evaluate(function (opts) { return window.renderScene(opts); }, OPTS);
  var b64 = result.png.replace(/^data:image\/png;base64,/, '');
  fs.writeFileSync(OUT, Buffer.from(b64, 'base64'));
  // the browser writes RGBA; the image is opaque, so flatten it to RGB where Pillow is about
  try {
    cp.execFileSync('python3', ['-c', 'import sys\nfrom PIL import Image\n' +
      'Image.open(sys.argv[1]).convert("RGB").save(sys.argv[1], optimize=True)', OUT]);
  } catch (e) { /* keep the RGBA file */ }
  console.log('wrote ' + OUT + ' (' + result.width + 'x' + result.height + ') in ' +
              Math.round((Date.now() - started) / 1000) + ' s');
  if (result.report) console.log(result.report);
  await browser.close();
})().catch(function (err) { console.error(err); process.exit(1); });
