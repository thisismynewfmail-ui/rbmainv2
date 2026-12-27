#!/usr/bin/env node
/* A real finger on the real page: the browser's own touch events, on the
   clock on the wall, where play.js uses the autopilot and no clock at all.
   Use it to prove that a gesture does what a thumb expects, how soon, and
   what a first-time player sees.  Needs the workbench (tools/pocket/serve.py).

     node tools/pocket/hand.js page_turner --map soup --do "wait 1500; swipe left; tap 195,600; shot"
     node tools/pocket/hand.js conga --do "drag 195,600 260,540 300,460 1200; shot" --eval "pocket.run.ctx.score"

   Steps, separated by semicolons (x,y are CSS pixels; ms after them):
     tap 195,600            press 195,600 (stays down)     move 210,580 80
     hold 195,600 800       release                        wait 500
     swipe left|right|up|down [120]   from the middle of the thumb's half
     swipe 100,600 300,600 140        drag x,y x,y x,y ... 900   (through them all)
     two 100,600 300,600    both thumbs tap together
     shot                   a picture now      eval pocket.phase      print something
   After every step but wait, press and move it also takes a picture; they are
   laid side by side in <out>/<world>_hand.png.  --title starts from the title
   screen instead of in a run; --first plays as somebody who never has (the
   coach's lessons); --size, --out, --port, --look as in play.js.  Any error on
   the page ends in exit code 1. */
'use strict';
const fs = require('fs'), path = require('path');
const argv = process.argv.slice(2), world = argv[0];
function arg(n, d) { const i = argv.indexOf('--' + n); return i >= 0 ? (argv[i + 1] === undefined || argv[i + 1].startsWith('--') ? true : argv[i + 1]) : d; }
let pw; for (const p of ['playwright', '/opt/node22/lib/node_modules/playwright']) { try { pw = require(p); break; } catch (e) { /* next */ } }
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  if (!world || world.startsWith('--') || !arg('do', '')) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(2); }
  const port = arg('port', process.env.POCKET_PORT || '8120'), [W, H] = String(arg('size', '390x844')).split('x').map(Number);
  const out = String(arg('out', path.join(process.cwd(), 'shots')));
  fs.mkdirSync(out, { recursive: true });
  const browser = await pw.chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, hasTouch: true, isMobile: true });
  const page = await ctx.newPage(), cdp = await ctx.newCDPSession(page), shots = [];
  let bad = 0;
  page.on('pageerror', e => { bad++; console.error('[page error]', e.message, (e.stack || '').split('\n').slice(1, 4).join(' | ')); });
  page.on('console', m => { if (m.type() === 'error') { bad++; console.error('[error]', m.text().slice(0, 400)); } });
  const q = { look: String(arg('look', 4)) };
  if (arg('map', null)) q.map = String(arg('map'));
  await page.goto('http://127.0.0.1:' + port + '/play/' + world + '?' + new URLSearchParams(q), { waitUntil: 'load' });
  await page.waitForFunction(() => window.pocket && window.pocket.phase !== 'boot', null, { timeout: 60000 });
  if (!arg('first', false)) await page.evaluate(() => pocket.world.maps.forEach(m => { pocket.progressOf(m.id).plays = 3; }));
  if (!arg('title', false)) {
    await page.evaluate(m => pocket.start(m), arg('map', null));
    await page.waitForFunction(() => pocket.phase === 'play' && !pocket.covering, null, { timeout: 60000 });
  }
  const down = new Map();
  const send = type => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: [...down].map(([id, p]) => ({ id, x: p[0], y: p[1] })) });
  const xy = s => s.split(',').map(Number), pt = s => /^-?[\d.]+,-?[\d.]+$/.test(s);
  async function press(p, id = 0) { down.set(id, p); await send('touchStart'); }
  async function release(id = 0) { down.delete(id); await send('touchEnd'); }
  async function glide(points, ms, id = 0) {
    // about sixty moves a second along the whole path, as a finger makes them
    const legs = points.slice(1).map((p, i) => Math.hypot(p[0] - points[i][0], p[1] - points[i][1])), all = legs.reduce((a, b) => a + b, 0) || 1, t0 = Date.now();
    for (;;) {
      const k = Math.min(1, (Date.now() - t0) / ms);
      let d = k * all, i = 0;
      while (i < legs.length - 1 && d > legs[i]) { d -= legs[i]; i++; }
      const f = legs[i] ? Math.min(1, d / legs[i]) : 1, a = points[i], b = points[i + 1] || a;
      down.set(id, [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
      await send('touchMove');
      if (k >= 1) return;
      await sleep(12);
    }
  }
  async function shoot(label) {
    const f = path.join(out, `${world}_hand_${shots.length}.png`);
    await page.screenshot({ path: f });
    const st = await page.evaluate(() => ({ phase: pocket.phase, t: pocket.run ? +pocket.run.time.toFixed(2) : 0, score: pocket.run ? pocket.run.ctx.score : 0 }));
    shots.push([label, f, st]);
    console.log(label.padEnd(34), JSON.stringify(st), arg('eval', null) ? JSON.stringify(await page.evaluate(String(arg('eval')))) : '');
  }
  const mid = [W / 2, H * 0.68], DIR = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] };
  for (const raw of String(arg('do')).split(';').map(s => s.trim()).filter(Boolean)) {
    const w = raw.split(/\s+/), cmd = w.shift(), pts = w.filter(pt).map(xy), nums = w.filter(s => /^[\d.]+$/.test(s)).map(Number);
    if (cmd === 'wait') { await sleep(nums[0] || 500); continue; }
    if (cmd === 'press') { await press(pts[0] || mid); continue; }
    if (cmd === 'move') { await glide([down.get(0) || mid, ...pts], nums[0] || 120); continue; }
    if (cmd === 'eval') { console.log(w.join(' '), '=>', JSON.stringify(await page.evaluate(w.join(' ')))); continue; }
    if (cmd === 'tap') { await press(pts[0] || mid); await sleep(45); await release(); await sleep(60); }
    else if (cmd === 'hold') { await press(pts[0] || mid); await sleep(nums[0] || 600); await release(); }
    else if (cmd === 'release') await release();
    else if (cmd === 'two') { await press(pts[0], 0); await press(pts[1], 1); await sleep(50); await release(0); await release(1); await sleep(60); }
    else if (cmd === 'swipe') {
      const d = DIR[w[0]], a = d ? mid : pts[0], b = d ? [mid[0] + d[0] * 110, mid[1] + d[1] * 110] : pts[1];
      await press(a); await glide([a, b], nums[0] || 110); await release(); await sleep(60);
    } else if (cmd === 'drag') { await press(pts[0]); await glide(pts, nums[0] || 700); await release(); }
    else if (cmd !== 'shot') { console.error('no such step: ' + raw); bad++; continue; }
    await shoot(raw);
  }
  const n = shots.length, cols = Math.min(W > H ? 3 : 7, n), cell = W > H ? 480 : 210, sheet = await browser.newPage({ viewport: { width: cols * (cell + 6) + 16, height: 400 } });
  await sheet.setContent('<body style="margin:8px;background:#20262e;font:11px sans-serif;color:#fff;display:grid;grid-template-columns:repeat(' + cols + ',' + cell + 'px);gap:6px">' +
    shots.map(([l, f, st]) => `<div><img style="width:100%;display:block" src="data:image/png;base64,${fs.readFileSync(f).toString('base64')}"><b>${l.replace(/</g, '&lt;')}</b><br>${st.t}s  ${st.score}</div>`).join('') + '</body>');
  const file = path.join(out, `${world}_hand.png`);
  await sheet.screenshot({ path: file, fullPage: true });
  shots.forEach(([, f]) => fs.unlinkSync(f));
  console.log(file);
  await browser.close();
  process.exit(bad ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
