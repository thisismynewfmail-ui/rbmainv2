// node sheet.js out.png name1 name2 ...   -- a contact sheet of decal painters
const fs = require('fs'), path = require('path');
let pw; for (const m of ['playwright', '/opt/node22/lib/node_modules/playwright']) { try { pw = require(m); break; } catch (e) {} }
const ROOT = process.cwd();
(async () => {
  const out = process.argv[2], names = process.argv.slice(3).filter(n => !n.startsWith('--js='));
  const extra = process.argv.slice(3).filter(n => n.startsWith('--js=')).map(n => n.slice(5));
  const b = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const cols = 8, cell = 150, rows = Math.ceil(names.length / cols);
  const page = await (await b.newContext({ viewport: { width: cols * cell, height: rows * (cell + 16) } })).newPage();
  page.on('pageerror', e => console.error('[page]', e.message));
  await page.setContent('<html><body style="margin:0;background:#556"><canvas id="s"></canvas></body></html>');
  for (const s of ['static/js/engine/gl.js', 'static/js/engine/geometry.js', 'static/js/engine/shapes.js', 'static/js/engine/textures.js', ...extra]) await page.addScriptTag({ path: path.join(ROOT, s) });
  const data = await page.evaluate(([names, cols, cell, rows]) => {
    const c = document.getElementById('s'); c.width = cols * cell; c.height = rows * (cell + 16);
    const x = c.getContext('2d'); x.fillStyle = '#6a7a9a'; x.fillRect(0, 0, c.width, c.height);
    names.forEach((n, i) => {
      const slot = Textures.decal(n); const cx = (i % cols) * cell, cy = Math.floor(i / cols) * (cell + 16);
      if (slot) x.drawImage(Textures.atlasCanvas, slot.x, slot.y, 128, 128, cx + 3, cy + 3, cell - 6, cell - 6);
      x.fillStyle = '#fff'; x.font = '12px sans-serif'; x.fillText(n + (slot ? '' : ' MISSING'), cx + 4, cy + cell + 9);
    });
    return c.toDataURL('image/png');
  }, [names, cols, cell, rows]);
  fs.writeFileSync(out, Buffer.from(data.split(',')[1], 'base64'));
  await b.close();
})();
