// draws the eight new emblems on one sheet, to look at
var pw = require('/opt/node22/lib/node_modules/playwright'), path = require('path'), fs = require('fs');
var ROOT = process.argv[2], OUT = process.argv[3];
(async function () {
  var b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  var page = await b.newPage({ viewport: { width: 1200, height: 340 } });
  page.on('pageerror', function (e) { console.error('[page]', e.message); });
  await page.setContent('<body style="margin:0;background:#2a1a12"></body>');
  // catch the painters as they register
  await page.addScriptTag({ path: path.join(ROOT, 'static/js/engine/gl.js') });
  await page.addScriptTag({ path: path.join(ROOT, 'static/js/engine/textures.js') });
  await page.evaluate(function () {
    window.__em = {};
    var was = Textures.registerEmblem;
    Textures.registerEmblem = function (n, f) { window.__em[n] = f; return was.call(Textures, n, f); };
  });
  await page.addScriptTag({ path: path.join(ROOT, 'static/js/engine/world_emblems.js') });
  await page.evaluate(function () {
    ['palais', 'cabinet', 'chess', 'onair', 'edelweiss', 'rangmahal', 'golem', 'lair'].forEach(function (n, i) {
      var c = document.createElement('canvas'); c.width = c.height = 128;
      c.style.cssText = 'width:145px;height:145px;margin:2px';
      window.__em['em_wd_' + n](c.getContext('2d'));
      document.body.appendChild(c);
    });
  });
  await page.screenshot({ path: OUT });
  await b.close();
})();
