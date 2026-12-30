#!/usr/bin/env node
/* Would it stutter on a cheap phone?  Plays each map by its own autopilot with
   the processor slowed to a quarter, and writes down what every single frame
   costs.  Needs the workbench: python3 tools/pocket/serve.py

     node tools/pocket/lag.js page_turner                 every map, 25 s of each
     node tools/pocket/lag.js page_turner --map soup,shh --seconds 60
     node tools/pocket/lag.js page_turner --map soup --worst     what the slowest
         frames were doing: when they came, and which functions the time went on
     node tools/pocket/lag.js page_turner --map soup --live      on the real clock
         as well: frames shown a second, dropped frames, and the page's own layout
   --slow 4 (how much slower than this machine), --seed 7, --look 4, --port 8120,
   --size 390x844, --json

   What the columns say, and the most each may be (LIMITS below; every number
   but the last few is at the slowed speed):

     create     building the map behind the curtain, ms
     frame      the page's own work in a middling frame and in the worst one in
                twenty, ms.  A phone has 16.7 for everything, graphics included
     hitches    frames over 16 ms after the first second.  One is felt
     churn      memory thrown away a second, KB: it comes back as pauses
     draws      draw calls in a frame, both passes
     tris       thousands of triangles in a frame, both passes
     sent       KB handed to the graphics chip in a frame
     late       programs built, pictures sent or meshes made in mid-play, when
                they belong behind the curtain: each is a stall on a phone

   The drawing itself is switched off (this machine has no graphics chip, and
   how fast it pretends to be one means nothing), so the page's work is what is
   timed, and the chip's is counted.  Exits 1 if any map is over a limit. */
'use strict';
const fs = require('fs');
const argv = process.argv.slice(2), world = argv[0];
function arg(n, d) { const i = argv.indexOf('--' + n); return i >= 0 ? (argv[i + 1] === undefined || argv[i + 1].startsWith('--') ? true : argv[i + 1]) : d; }
let pw; for (const p of ['playwright', '/opt/node22/lib/node_modules/playwright']) { try { pw = require(p); break; } catch (e) { /* next */ } }

const LIMITS = { create: 900, mid: 5, busy: 8, hitches: 2, churn: 900, draws: 160, tris: 260, sent: 260, late: 4 };

(async () => {
  if (!world || world.startsWith('--')) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(2); }
  const port = arg('port', process.env.POCKET_PORT || '8120'), [W, H] = String(arg('size', '390x844')).split('x').map(Number);
  const slow = Number(arg('slow', 4)), secs = Number(arg('seconds', 25)), seed = Number(arg('seed', 7)), look = String(arg('look', 4));
  const browser = await pw.chromium.launch({ args: ['--js-flags=--expose-gc', '--enable-precise-memory-info', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
  // every graphics call is counted, and the drawing ones go no further
  await ctx.addInitScript(() => {
    const T = window.gpu = { draws: 0, tris: 0, bytes: 0, late: 0, why: {}, live: false };
    const size = a => !a ? 0 : typeof a === 'number' ? a : a.byteLength || (a.width || 0) * (a.height || 0) * 4;
    const why = n => { if (T.live) { T.late++; T.why[n] = (T.why[n] || 0) + 1; } };
    [window.WebGLRenderingContext, window.WebGL2RenderingContext].filter(Boolean).forEach(C => {
      const P = C.prototype, wrap = (n, fn) => { const was = P[n]; if (was) P[n] = function () { return fn.call(this, was, arguments); }; };
      const draw = (mode, n, times) => { T.draws++; T.tris += (mode === 5 || mode === 6 ? Math.max(0, n - 2) : n / 3) * (times || 1); };
      wrap('drawArrays', function (w, a) { draw(a[0], a[2]); });
      wrap('drawElements', function (w, a) { draw(a[0], a[1]); });
      wrap('drawArraysInstanced', function (w, a) { draw(a[0], a[2], a[3]); });
      wrap('drawElementsInstanced', function (w, a) { draw(a[0], a[1], a[4]); });
      wrap('bufferData', function (w, a) { if (typeof a[1] !== 'number') T.bytes += size(a[1]); if (a[2] === 35044 && size(a[1]) > 0) T.baked = (T.baked || 0) + size(a[1]); return w.apply(this, a); });
      wrap('bufferSubData', function (w, a) { T.bytes += size(a[2]); return w.apply(this, a); });
      wrap('linkProgram', function (w, a) { why('program'); return w.apply(this, a); });
      wrap('texImage2D', function (w, a) { why('picture'); return w.apply(this, a); });
      wrap('texSubImage2D', function (w, a) { why('picture part'); return w.apply(this, a); });
      wrap('generateMipmap', function (w, a) { why('mipmaps'); return w.apply(this, a); });
    });
  });
  const page = await ctx.newPage(), cdp = await ctx.newCDPSession(page);
  let errors = 0;
  page.on('pageerror', e => { errors++; console.error('[page error]', e.message); });
  await page.goto('http://127.0.0.1:' + port + '/play/' + world + '?' + new URLSearchParams({ test: 1, look }), { waitUntil: 'load' });
  await page.waitForFunction(() => window.pocket && window.pocket.phase !== 'boot', null, { timeout: 60000 });
  const maps = arg('map', null) ? String(arg('map')).split(',') : await page.evaluate(() => pocket.world.maps.map(m => m.id));
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: slow });
  // the first map pays for warming everything up: play a little of it for nothing
  await page.evaluate(([m]) => { pocket.test.play(m, { seed: 3 }); for (let i = 0; i < 240; i++) { pocket.step(1 / 60); pocket.draw(1 / 60); } }, [maps[0]]);

  const rows = [], pct = (a, k) => a[Math.min(a.length - 1, Math.floor(a.length * k))];
  for (const map of maps) {
    if (arg('worst', false)) { await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 250 }); await cdp.send('Profiler.start');
      await cdp.send('HeapProfiler.enable'); await cdp.send('HeapProfiler.startSampling', { samplingInterval: 8192, includeObjectsCollectedByMajorGC: true, includeObjectsCollectedByMinorGC: true }); }
    let r;
    try {
      r = await page.evaluate(async ([m, secs, seed]) => {
        pocket.clear(); gc();
        gpu.live = false; gpu.late = 0; gpu.why = {};
        const c0 = performance.now(); pocket.test.play(m, { seed }); pocket.draw(1 / 60);
        const create = performance.now() - c0, ms = [], out = { create, when: [], draws: [], tris: [], sent: [], late: 0 };
        let heap = performance.memory.usedJSHeapSize, thrown = 0, over = 0;
        for (let i = 0; i < secs * 60; i++) {
          gpu.draws = gpu.tris = gpu.bytes = 0; gpu.live = i > 60 && !pocket.run.over;
          const t = performance.now(); pocket.step(1 / 60); const u = performance.now(); pocket.draw(1 / 60); const v = performance.now();
          if (i > 60) { ms.push(v - t); if (v - t > 12) out.when.push([+(i / 60).toFixed(2), +(u - t).toFixed(1), +(v - u).toFixed(1)]); }
          out.draws.push(gpu.draws); out.tris.push(gpu.tris / 1000); out.sent.push(gpu.bytes / 1024);
          const h = performance.memory.usedJSHeapSize; if (h > heap) thrown += h - heap; heap = h;
          if (i % 30 === 29) await new Promise(q => setTimeout(q, 0));          // let the page breathe
          if (pocket.run.over && ++over > 120) { out.ended = i / 60; break; }
        }
        out.ms = ms; out.churn = thrown / 1024 / (ms.length / 60); out.late = gpu.late; out.why = gpu.why;
        return out;
      }, [map, secs, seed]);
    } catch (e) { errors++; console.error(map, String(e.message).split('\n')[0]); continue; }
    const s = r.ms.slice().sort((a, b) => a - b), row = {
      map, create: Math.round(r.create), mid: +pct(s, 0.5).toFixed(1), busy: +pct(s, 0.95).toFixed(1), worst: +s[s.length - 1].toFixed(1),
      hitches: s.filter(x => x > 16).length, churn: Math.round(r.churn), draws: Math.round(Math.max(...r.draws)), tris: Math.round(pct(r.tris.slice().sort((a, b) => a - b), 0.95)),
      sent: Math.round(pct(r.sent.slice().sort((a, b) => a - b), 0.95)), late: r.late };
    row.over = Object.keys(LIMITS).filter(k => row[k] > LIMITS[k]);
    if (arg('live', false)) {
      // on the clock: what is really shown, with the page's own layout and painting in it
      const before = {}, after = {}, read = async o => (await cdp.send('Performance.getMetrics')).metrics.forEach(m => { o[m.name] = m.value; });
      await cdp.send('Performance.enable'); await read(before);
      const f = await page.evaluate(([m, seed, secs]) => new Promise(done => {
        pocket.test.play(m, { seed }); const gaps = []; let last = 0, t0 = 0;
        requestAnimationFrame(function tick(now) { if (last) gaps.push(now - last); else t0 = now; last = now; pocket.frame(now); if (now - t0 < secs * 1000) requestAnimationFrame(tick); else done(gaps); });
      }), [map, seed, Math.min(12, secs)]);
      await read(after);
      const all = f.reduce((a, b) => a + b, 0), took = k => (after[k] - before[k]) / all * 1e6;
      Object.assign(row, { shown: +(f.length / all * 1000).toFixed(1), dropped: f.filter(x => x > 25).length, layout: +(took('LayoutDuration') + took('RecalcStyleDuration')).toFixed(1), layouts: Math.round((after.LayoutCount - before.LayoutCount) / all * 1000) });
    }
    rows.push(row);
    if (!arg('json', false)) {
      if (rows.length === 1) console.log('map'.padEnd(22) + 'create  frame mid/busy/worst  hitches  churn  draws  tris   sent  late');
      console.log(row.map.padEnd(22) + String(row.create).padStart(6) + `${row.mid.toFixed(1)} /${row.busy.toFixed(1).padStart(5)} /${row.worst.toFixed(1).padStart(5)}`.padStart(24) + String(row.hitches).padStart(9) + String(row.churn).padStart(7) +
        String(row.draws).padStart(7) + (row.tris + 'k').padStart(6) + String(row.sent).padStart(7) + String(row.late).padStart(6) + (row.over.length ? '   OVER: ' + row.over.join(', ') : '   ok') +
        (row.shown ? `   live ${row.shown}/s, ${row.dropped} dropped, layout ${row.layout} ms a second (${row.layouts})` : ''));
      if (r.late) console.log('    late: ' + Object.entries(r.why).map(([k, n]) => k + ' x' + n).join(', '));
    }
    if (arg('worst', false)) {
      const prof = (await cdp.send('Profiler.stop')).profile, self = {}, by = {};
      prof.nodes.forEach(n => { by[n.id] = n; });
      prof.samples.forEach((id, i) => { const n = by[id].callFrame, k = (n.functionName || '(anonymous)') + '  ' + n.url.split('/').slice(-2).join('/').split('?')[0] + ':' + (n.lineNumber + 1); self[k] = (self[k] || 0) + prof.timeDeltas[i]; });
      const all = Object.values(self).reduce((a, b) => a + b, 0);
      console.log('    slowest frames (at, step ms, draw ms): ' + (r.when.sort((a, b) => b[1] + b[2] - a[1] - a[2]).slice(0, 8).map(w => w.join(' ')).join(' | ') || 'none over 12 ms'));
      const name = n => (n.functionName || '(anonymous)') + '  ' + n.url.split('/').slice(-2).join('/').split('?')[0] + ':' + (n.lineNumber + 1);
      const heap = (await cdp.send('HeapProfiler.stopSampling')).profile, made = {};
      (function walk(n) { const k = name(n.callFrame), b = n.selfSize; made[k] = (made[k] || 0) + b; n.children.forEach(walk); })(heap.head);
      const top = Object.entries(self).filter(([k]) => !/^\((idle|program|root)\)/.test(k)).sort((a, b) => b[1] - a[1]).slice(0, 18), litter = Object.entries(made).filter(([k]) => !/evaluate|\(root\)|get memory/.test(k)).sort((a, b) => b[1] - a[1]).slice(0, 18);
      console.log('    ' + 'where the time goes'.padEnd(58) + 'who throws memory away (KB a second)');
      for (let i = 0; i < 18; i++) console.log('    ' + (top[i] ? (top[i][1] / all * 100).toFixed(1).padStart(5) + '%  ' + top[i][0] : '').padEnd(58) + (litter[i] ? (litter[i][1] / 1024 / (r.ms.length / 60)).toFixed(0).padStart(6) + '  ' + litter[i][0] : ''));
    }
  }
  if (arg('json', false)) console.log(JSON.stringify(rows));
  const bad = rows.filter(r => r.over.length);
  if (!arg('json', false)) {
    console.log('limits'.padEnd(22) + String(LIMITS.create).padStart(6) + `${LIMITS.mid} / ${LIMITS.busy} / 16`.padStart(24) + String(LIMITS.hitches).padStart(9) + String(LIMITS.churn).padStart(7) + String(LIMITS.draws).padStart(7) + (LIMITS.tris + 'k').padStart(6) + String(LIMITS.sent).padStart(7) + String(LIMITS.late).padStart(6));
    console.log(bad.length ? `TOO HEAVY: ${bad.length} of ${rows.length} maps` : `smooth: ${rows.length} maps`);
  }
  await browser.close();
  process.exit(bad.length || errors ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
