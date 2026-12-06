#!/usr/bin/env node
/* Contact sheets of the animals (static/js/game/fauna.js), for looking at
   them rather than at their numbers.

     node tools/faunasheet.js                       # every kind, every pose
     node tools/faunasheet.js --kinds sheep,horse --out /tmp/beasts.png
     node tools/faunasheet.js --birds crow,gull

   Each four-legged kind is drawn standing, walking, at its middle gait, at
   a flat-out run, grazing and lying down, from the side and from three
   quarters; each bird perched, pecking, and on the wing at the top and
   bottom of its beat.  Renders with the game's own renderer in headless
   Chromium against a running server (BLOCKHAVEN_PORT or --port, 8972 by
   default). */
'use strict';

var path = require('path');

function arg(name, fallback) {
  var i = process.argv.indexOf('--' + name);
  return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : fallback;
}

var PORT = arg('port', process.env.BLOCKHAVEN_PORT || '8972');
var OUT = arg('out', path.join(process.cwd(), 'faunasheet.png'));
var TILE = parseInt(arg('tile', '210'), 10);

function loadPlaywright() {
  var tries = ['playwright', '/opt/node22/lib/node_modules/playwright'];
  for (var i = 0; i < tries.length; i++) {
    try { return require(tries[i]); } catch (e) { /* next */ }
  }
  throw new Error('playwright is not installed');
}

(async function main() {
  var pw = loadPlaywright();
  var browser = await pw.chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
  });
  var page = await browser.newPage({ viewport: { width: 1600, height: 1000 } });
  var errors = [];
  page.on('console', function (msg) { if (msg.type() === 'error') errors.push(msg.text()); });
  page.on('pageerror', function (err) { errors.push(String(err)); });
  await page.goto('http://127.0.0.1:' + PORT + '/market', { waitUntil: 'load' });
  await page.waitForFunction(function () { return !!(window.Renderer && window.Textures); });
  if (!(await page.evaluate(function () { return !!window.GameAudio; }))) {
    await page.addScriptTag({ url: '/static/js/engine/audio.js' });
  }
  await page.addScriptTag({ url: '/static/js/game/rigs.js' });
  await page.addScriptTag({ url: '/static/js/game/fauna.js' });
  var request = {
    kinds: (arg('kinds', '') || '').split(',').filter(Boolean),
    birds: (arg('birds', '') || '').split(',').filter(Boolean),
    tile: TILE, only: arg('only', '')
  };
  var info = await page.evaluate(function (req) {
    var F = window.Fauna, Rigs = window.Rigs;
    var kinds = req.kinds.length ? req.kinds : (req.birds.length ? [] : Object.keys(F.QUAD));
    var birds = req.birds.length ? req.birds : (req.kinds.length ? [] : Object.keys(F.BIRD));
    var W = req.tile;
    var off = document.createElement('canvas');
    off.width = W * 2; off.height = W * 2;
    var renderer = new Renderer(off, { antialias: true, preserveDrawingBuffer: true });
    var SKY = { top: '#9fc6e8', horizon: '#eef5fb', sun: [0.45, 0.8, 0.35], clouds: 0, tint: '#ffffff' };
    function shoot(drawFn, mid, size, angle, tilt) {
      renderer.setSky(SKY);
      renderer.buildStatic([]);
      renderer.beginFrame(0.016);
      var pen = new Rigs.Pen(renderer);
      // a patch of ground
      renderer.pushRaw('box', mid[0], -0.25, mid[2], 0, 0, 0, size * 3, 0.5, size * 3, [0.42, 0.56, 0.3], 1, 0, 0, 0, null, false);
      var dist = size * 1.25 / Math.tan(20 * Math.PI / 180) * 0.5 + size * 0.5;
      var eye = [mid[0] + Math.sin(angle) * Math.cos(tilt) * dist, mid[1] + Math.sin(tilt) * dist,
                 mid[2] + Math.cos(angle) * Math.cos(tilt) * dist];
      pen.eye = eye;
      drawFn(pen);
      renderer.setCameraMatrix(eye, mid, 40);
      renderer.render();
      var copy = document.createElement('canvas');
      copy.width = W; copy.height = W;
      copy.getContext('2d').drawImage(off, 0, 0, W, W);
      return copy;
    }
    // run a creature through ``secs`` of moving at ``speed`` (or standing
    // with ``want``) so its state is what the game would show
    function settle(A, speed, want, secs, t0) {
      var S = F.state([0, 0, 0], 0, A.seed);
      var dt = 1 / 30, x = 0, z = 0, t = t0 || 1000;
      for (var i = 0; i < secs * 30; i++) {
        z += speed * dt;
        t += dt;
        F.drive(A, S, [x, 0, z], dt, t, want);
      }
      S.pos = [0, 0, 0];
      return { S: S, t: t };
    }
    var tiles = [];
    kinds.forEach(function (kind) {
      var D = F.QUAD[kind];
      var poses = [
        ['stand', 0, {}], ['walk', D.walk, {}], ['trot', D.canter || D.trot, {}], ['run', D.run, {}],
        ['graze', 0, { graze: 1 }], ['lie', 0, { lie: 1 }]
      ];
      var size = Math.max(D.body[2], D.bodyY + D.neck.len) * 1.5 + 2;
      var cells = [];
      poses.forEach(function (ps, pi) {
        var A = F.quad(kind, 7 + pi * 3);
        var st = settle(A, ps[1], ps[2], ps[0] === 'lie' || ps[0] === 'graze' ? 6 : 2.4, 1000 + pi * 3.3);
        var mid = [0, D.bodyY * 0.75 * A.k, 0];
        cells.push({ label: kind + ' ' + ps[0] + (ps[1] ? ' (' + st.S.gait + ')' : ''),
                     c: shoot(function (pen) { F.draw(pen, A, st.S, st.t, 2); }, mid, size, Math.PI / 2, 0.12) });
        if (pi === 0 || pi === 3) {
          cells.push({ label: kind + ' ' + ps[0] + ' 3/4',
                       c: shoot(function (pen) { F.draw(pen, A, st.S, st.t, 2); }, mid, size, 0.7, 0.25) });
        }
      });
      tiles.push(cells);
    });
    birds.forEach(function (kind) {
      var D = F.BIRD[kind];
      var cells = [];
      var size = D.span * 1.1 + 1;
      var poses = [['perched', { spread: 0, legs: 1, glide: 0, flap: 0 }],
                   ['pecking', { spread: 0, legs: 1, peck: 1 }],
                   ['wings up', { spread: 1, legs: 0, flap: Math.PI * 0.5, glide: 0 }],
                   ['wings down', { spread: 1, legs: 0, flap: -Math.PI * 0.5, glide: 0 }],
                   ['gliding', { spread: 1, legs: 0, glide: 1, roll: 0.3 }]];
      poses.forEach(function (ps, pi) {
        var A = F.bird(kind, 3 + pi);
        var S = { pos: [0, 0, 0], yaw: 0, pitch: 0, roll: ps[1].roll || 0, spread: ps[1].spread, legs: ps[1].legs,
                  flap: ps[1].flap || 0, glide: ps[1].glide || 0, peck: ps[1].peck || 0, look: 0 };
        var mid = [0, D.len * 0.6 * A.k, 0];
        cells.push({ label: kind + ' ' + ps[0],
                     c: shoot(function (pen) { F.draw(pen, A, S, 1000, 2); }, mid, size, pi < 2 ? 1.2 : 0.5,
                              pi < 2 ? 0.2 : 0.5) });
      });
      tiles.push(cells);
    });
    var root = document.createElement('div');
    root.id = 'sheet';
    root.style.cssText = 'position:fixed;left:0;top:0;z-index:99999;background:#20262e;padding:8px;' +
      'display:grid;gap:6px;font:11px Verdana;color:#e8eef5';
    var cols = Math.max.apply(null, tiles.map(function (r) { return r.length; }));
    root.style.gridTemplateColumns = 'repeat(' + cols + ', ' + W + 'px)';
    tiles.forEach(function (row) {
      for (var i = 0; i < cols; i++) {
        var cell = document.createElement('div');
        cell.style.cssText = 'position:relative;width:' + W + 'px;height:' + (W + 14) + 'px';
        if (row[i]) {
          cell.appendChild(row[i].c);
          var label = document.createElement('div');
          label.textContent = row[i].label;
          cell.appendChild(label);
        }
        root.appendChild(cell);
      }
    });
    document.body.appendChild(root);
    window.scrollTo(0, 0);
    return { rows: tiles.length, width: root.scrollWidth, height: root.scrollHeight };
  }, request);
  await page.setViewportSize({ width: Math.max(400, info.width + 20), height: Math.max(300, info.height + 20) });
  var sheet = await page.$('#sheet');
  await sheet.screenshot({ path: OUT });
  console.log('rendered ' + info.rows + ' row(s) -> ' + OUT);
  if (errors.length) console.log('page errors:\n  ' + errors.slice(0, 10).join('\n  '));
  await browser.close();
})().catch(function (err) { console.error(err); process.exit(1); });
