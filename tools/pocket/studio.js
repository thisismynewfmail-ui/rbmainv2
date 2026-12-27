#!/usr/bin/env node
/* The Pocket Worlds' picture studio: a photograph of every map, taken inside
   the game itself, for the world cards, the world page, the map picker and
   the join shuffle's reel.

     python3 tools/pocket/serve.py &                 # the workbench, on 8120
     node tools/pocket/studio.js page_turner         # one world: card + every map
     node tools/pocket/studio.js                     # all of them
     node tools/pocket/studio.js conga --map beach,moon --keep
         only those (the rest of the set is left as it is); --keep leaves the
         full-size PNGs in --out (default: the system's temporary folder)

   Each map is played by its autopilot for a few seconds (the map's own
   ``photo: {at: seconds, seed: n}``, or 6), then the run's photo() sets the
   shot up -- camera, poses, the moment -- and it is drawn at twice the size
   with a big shadow map, given the studio's grade (a little bloom, a little
   depth in the corners) and packed by tools/pocket/pack.py into
   static/img/thumbs/<world>/, where app/models/worlds.py finds it.  The
   world's own card is photo('card') on the map named by the game's
   ``card: {map, at, seed}``.  Options: --port 8120, --look 11, --jobs 2     */
'use strict';
const fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process');
const argv = process.argv.slice(2);
function arg(n, d) { const i = argv.indexOf('--' + n); return i >= 0 ? (argv[i + 1] === undefined || argv[i + 1].startsWith('--') ? true : argv[i + 1]) : d; }
let pw; for (const p of ['playwright', '/opt/node22/lib/node_modules/playwright']) { try { pw = require(p); break; } catch (e) { /* next */ } }
const ROOT = path.resolve(__dirname, '../..'), PORT = arg('port', process.env.POCKET_PORT || '8120'), W = 1280, H = 720;
const OUT = String(arg('out', path.join(os.tmpdir(), 'pocket-studio')));

(async () => {
  let worlds = argv[0] && !argv[0].startsWith('--') ? argv[0].split(',') : null;
  if (!worlds) {
    const html = await (await fetch('http://127.0.0.1:' + PORT + '/')).text();
    worlds = Array.from(html.matchAll(/\/play\/([a-z_0-9]+)/g)).map(m => m[1]);
  }
  const browser = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  let bad = 0;
  for (const world of worlds) {
    const dir = path.join(OUT, world);
    fs.mkdirSync(dir, { recursive: true });
    async function open() {
      const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
      page.on('pageerror', e => { bad++; console.error('[' + world + ']', e.message); });
      await page.goto('http://127.0.0.1:' + PORT + '/play/' + world + '?test=1&look=' + arg('look', 11), { waitUntil: 'load' });
      await page.waitForFunction(() => window.pocket && window.pocket.phase !== 'boot');
      return page;
    }
    const first = await open();
    const info = await first.evaluate(() => ({ maps: pocket.world.maps.map(m => m.id), card: pocket.def.card || {} }));
    const want = arg('map', null) ? String(arg('map')).split(',') : ['card'].concat(info.maps);
    const jobs = want.slice();
    async function worker(page) {
      while (jobs.length) {
        const id = jobs.shift(), card = id === 'card', map = card ? info.card.map || info.maps[0] : id;
        try {
          const data = await page.evaluate(([map, card, spec]) => {
            const def = PK.mapOf(pocket.world.id, map) || {}, shot = card ? spec : (def.photo || {});
            const run = pocket.test.play(map, { seed: shot.seed === undefined ? 7 : shot.seed, auto: true });
            pocket.test.step(shot.at === undefined ? 6 : shot.at);
            pocket.ui.show(false);
            const g = pocket.g;
            g.setQuality('high');
            if (g.shadow.on) { g.shadow.res = 3072; g.makeShadowMap(3072); }
            g.pixelRatio = 2; g.renderScale = 1; g.resize(1280, 720);
            const cam = g.cam; cam.trauma = 0; cam.kickFov.set(0); cam.punchX.set(0); cam.punchY.set(0); cam.punchZ.set(0);
            if (run.inst.photo) run.inst.photo(card ? 'card' : map);
            // the picture, then the glow of its bright parts and the corners' fall-off
            pocket.draw(0);
            const c = document.createElement('canvas'); c.width = 2560; c.height = 1440;
            const x = c.getContext('2d');
            x.drawImage(pocket.canvas, 0, 0, 2560, 1440);
            const s = document.createElement('canvas'); s.width = 640; s.height = 360;
            const y = s.getContext('2d');
            y.filter = 'brightness(0.92) contrast(2.6) brightness(0.62)'; y.drawImage(c, 0, 0, 640, 360);
            x.globalCompositeOperation = 'screen'; x.globalAlpha = 0.20; x.filter = 'blur(26px)'; x.drawImage(s, 0, 0, 2560, 1440);
            x.filter = 'none'; x.globalAlpha = 1; x.globalCompositeOperation = 'multiply';
            const v = x.createRadialGradient(1280, 690, 700, 1280, 720, 1650); v.addColorStop(0, '#ffffff'); v.addColorStop(1, '#a9adc4');
            x.fillStyle = v; x.fillRect(0, 0, 2560, 1440);
            const o = document.createElement('canvas'); o.width = 1280; o.height = 720;
            const z = o.getContext('2d'); z.imageSmoothingQuality = 'high'; z.drawImage(c, 0, 0, 1280, 720);
            return o.toDataURL('image/png');
          }, [map, card, info.card]);
          fs.writeFileSync(path.join(dir, id + '.png'), Buffer.from(data.split(',')[1], 'base64'));
          console.log(world + ' ' + id);
        } catch (e) { bad++; console.error(world + ' ' + id + ': ' + String(e.message).split('\n')[0]); }
      }
    }
    const pages = [first];
    for (let i = 1; i < Math.min(Number(arg('jobs', 2)), jobs.length); i++) pages.push(await open());
    await Promise.all(pages.map(worker));
    await Promise.all(pages.map(p => p.close()));
    const r = cp.spawnSync('python3', [path.join(__dirname, 'pack.py'), world, dir], { encoding: 'utf8' });
    process.stdout.write(r.stdout || ''); process.stderr.write(r.stderr || '');
    if (r.status) bad++;
    if (!arg('keep', false) && !arg('out', null)) fs.rmSync(dir, { recursive: true, force: true });
  }
  await browser.close();
  process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
