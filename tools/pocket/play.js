#!/usr/bin/env node
/* Plays the Pocket Worlds without a hand: pictures of them, and proof that
   every map can be played.  Needs the workbench: python3 tools/pocket/serve.py

     node tools/pocket/play.js page_turner --map once --at 2,8,20 --out shots
         the map played by its own autopilot, photographed at those seconds
     node tools/pocket/play.js page_turner --title        the title screen
     node tools/pocket/play.js page_turner --check        every map, no pictures:
         runs to the end (or --seconds, 150), with --seeds N seeds each; prints
         score, stars, time, CPU per frame; exits 1 on an error, a map that
         scores nothing, or one that throws
     node tools/pocket/play.js page_turner --sheet        one contact sheet of
         every map in play (--at 6)
     node tools/pocket/play.js page_turner --leak         each map (or --map) played
         ten times over, six seconds a go (--seconds): what is left behind afterwards
         in the graphics memory, in the page's own and on the page; exits 1 on a leak
   Options: --port 8120  --size 390x844 | 844x390 | 820x1180  --dpr 1  --seed 7
     --look 4  --noauto  --live (real clock, for the HUD's own animations)
     --eval "js"  run in the page after each shot (window.pocket is the app)
     --calls  save a frame at each big call-out, --json (for --check)          */
'use strict';
const fs = require('fs'), path = require('path');
const argv = process.argv.slice(2);
const world = argv[0];
function arg(n, d) { const i = argv.indexOf('--' + n); return i >= 0 ? (argv[i + 1] === undefined || argv[i + 1].startsWith('--') ? true : argv[i + 1]) : d; }
let pw; for (const p of ['playwright', '/opt/node22/lib/node_modules/playwright']) { try { pw = require(p); break; } catch (e) { /* next */ } }

(async () => {
  if (!world || world.startsWith('--')) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(2); }
  const port = arg('port', process.env.POCKET_PORT || '8120'), [W, H] = String(arg('size', '390x844')).split('x').map(Number);
  const out = String(arg('out', path.join(process.cwd(), 'shots'))), dpr = Number(arg('dpr', 1));
  const browser = await pw.chromium.launch({ args: ['--js-flags=--expose-gc', '--enable-precise-memory-info', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: dpr, hasTouch: true, isMobile: true });
  let bad = 0;
  async function open(q) {
    const page = await ctx.newPage();
    page.on('pageerror', e => { bad++; console.error('[page error]', e.message, (e.stack || '').split('\n').slice(1, 4).join(' | ')); });
    page.on('console', m => { if (m.type() === 'error' || (m.type() === 'warning' && !/GL Driver|GPU stall|willReadFrequently/.test(m.text()))) { if (m.type() === 'error') bad++; console.error('[' + m.type() + ']', m.text().slice(0, 500)); } });
    await page.goto('http://127.0.0.1:' + port + '/play/' + world + '?' + new URLSearchParams(q), { waitUntil: 'load' });
    await page.waitForFunction(() => window.pocket && window.pocket.phase !== 'boot', null, { timeout: 60000 });
    return page;
  }
  const look = String(arg('look', 4)), seed = Number(arg('seed', 7)), auto = !arg('noauto', false);

  if (arg('check', false)) {
    const probe = await open({ test: 1, look });
    const maps = arg('map', null) ? String(arg('map')).split(',') : await probe.evaluate(() => pocket.world.maps.map(m => m.id));
    await probe.close();
    const seeds = Number(arg('seeds', 1)), secs = Number(arg('seconds', 150)), rows = [];
    // several pages at once: each is its own process
    const jobs = []; maps.forEach(m => { for (let s = 0; s < seeds; s++) jobs.push([m, seed + s * 101]); });
    await Promise.all(Array.from({ length: Math.min(4, jobs.length) }, async () => {
      const page = await open({ test: 1, look });
      while (jobs.length) {
        const [m, s] = jobs.shift();
        try { rows.push(Object.assign(await page.evaluate(([m, s, t]) => pocket.test.run(m, { seconds: t, seed: s, auto: true }), [m, s, secs]), { seed: s })); }
        catch (e) { bad++; rows.push({ map: m, seed: s, error: String(e.message).split('\n')[0] }); }
      }
      await page.close();
    }));
    rows.sort((a, b) => maps.indexOf(a.map) - maps.indexOf(b.map) || a.seed - b.seed);
    if (arg('json', false)) console.log(JSON.stringify(rows));
    else rows.forEach(r => console.log(r.error ? `${r.map.padEnd(22)} ERROR ${r.error}` : `${r.map.padEnd(22)} score ${String(r.score).padStart(8)}  ${'*'.repeat(r.stars).padEnd(3)}  ${r.over ? (r.won === false ? 'lost' : 'done') : 'still going'} ${String(r.seconds).padStart(6)}s  ${r.cpu}ms/frame (worst ${r.slowest})${r.secret ? '  GOLD' : ''}  ${(r.lines || []).map(l => l.join(' ')).join(', ')}`));
    const zero = rows.filter(r => !r.error && !(r.score > 0));
    if (zero.length) { bad++; console.error('no score on: ' + zero.map(r => r.map).join(', ')); }
    console.log(bad ? `FAILED (${bad})` : `ok: ${rows.length} runs`);
    await browser.close();
    process.exit(bad ? 1 : 0);
  }

  if (arg('leak', false)) {
    const page = await open({ test: 1, look });
    const maps = arg('map', null) ? String(arg('map')).split(',') : await page.evaluate(() => pocket.world.maps.map(m => m.id));
    await page.evaluate(() => {
      const gl = pocket.g.gl, live = window.alive = {};
      ['Buffer', 'VertexArray', 'Texture', 'Framebuffer', 'Renderbuffer', 'Program'].forEach(n => {
        const make = gl['create' + n], drop = gl['delete' + n];
        if (!make) return;
        live[n] = 0;
        gl['create' + n] = function () { live[n]++; return make.apply(gl, arguments); };
        gl['delete' + n] = function (o) { if (o) live[n]--; return drop.apply(gl, arguments); };
      });
      window.goes = (map, times, sec) => {
        for (let i = 0; i < times; i++) { pocket.test.play(map, { seed: 7 + i }); pocket.test.step(sec); pocket.test.draw(); }
        pocket.title(map, true); pocket.clear(); gc();
        return { heap: performance.memory.usedJSHeapSize / 1024, gl: Object.values(live).reduce((a, b) => a + b, 0), groups: pocket.g.groups.length, nodes: document.getElementsByTagName('*').length };
      };
    });
    const secs = Number(arg('seconds', 6)), many = Number(arg('times', 10));
    for (const m of maps) {
      const a = await page.evaluate(([m, s]) => goes(m, 4, s), [m, secs]), b = await page.evaluate(([m, n, s]) => goes(m, n, s), [m, many, secs]);
      const kb = (b.heap - a.heap) / many, wrong = b.gl > a.gl || b.groups > 0 || kb > 150 || b.nodes > a.nodes + 8;
      if (wrong) bad++;
      console.log(`${m.padEnd(22)} ${wrong ? 'LEAKS' : 'clean'}  heap ${kb >= 0 ? '+' : ''}${kb.toFixed(0)} KB a run, graphics objects ${b.gl - a.gl >= 0 ? '+' : ''}${b.gl - a.gl}, groups left ${b.groups}, page elements ${b.nodes - a.nodes >= 0 ? '+' : ''}${b.nodes - a.nodes}`);
    }
    await browser.close();
    process.exit(bad ? 1 : 0);
  }

  fs.mkdirSync(out, { recursive: true });
  if (arg('title', false)) {
    const page = await open(Object.assign({ look }, arg('map', null) ? { map: arg('map') } : {}));
    await page.waitForTimeout(Number(arg('wait', 2500)));
    const f = path.join(out, `${world}_title.png`);
    await page.screenshot({ path: f }); console.log(f);
  } else {
    const page = await open({ test: 1, look });
    const maps = arg('map', null) ? String(arg('map')).split(',') : (arg('sheet', false) ? await page.evaluate(() => pocket.world.maps.map(m => m.id)) : [await page.evaluate(() => pocket.mapId)]);
    const at = String(arg('at', arg('sheet', false) ? '6' : '1,5,12')).split(',').map(Number), files = [];
    for (const m of maps) {
      await page.evaluate(([m, s, a]) => { pocket.test.play(m, { seed: s, auto: a }); }, [m, seed, auto]);
      let t = 0;
      for (const s of at) {
        await page.evaluate(([d]) => { pocket.test.step(d); pocket.test.draw(); }, [s - t]); t = s;
        await page.waitForTimeout(arg('live', false) ? 500 : 60);
        const f = path.join(out, `${world}_${m}_${s}.png`);
        await page.screenshot({ path: f }); files.push([m, f]);
        const st = await page.evaluate(() => ({ score: pocket.run.ctx.score, over: pocket.run.over, stats: pocket.g.stats }));
        console.log(f, JSON.stringify(st));
        if (arg('eval', null)) console.log(JSON.stringify(await page.evaluate(String(arg('eval')))));
      }
    }
    if (arg('sheet', false)) {
      const p2 = await ctx.browser().newPage({ viewport: { width: 1500, height: 900 } });
      const cols = Math.min(8, files.length), w = Math.floor(1480 / cols);
      await p2.setContent('<body style="margin:8px;background:#20262e;font:12px sans-serif;color:#fff;display:grid;grid-template-columns:repeat(' + cols + ',' + (w - 6) + 'px);gap:6px">' +
        files.map(([m, f]) => `<div><img style="width:100%;display:block" src="data:image/png;base64,${fs.readFileSync(f).toString('base64')}"><b>${m}</b></div>`).join('') + '</body>');
      const f = path.join(out, `${world}_sheet.png`);
      await p2.screenshot({ path: f, fullPage: true }); console.log(f);
    }
  }
  await browser.close();
  process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
