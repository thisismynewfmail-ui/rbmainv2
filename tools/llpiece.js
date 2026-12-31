#!/usr/bin/env node
/* What tools/llpiece.py runs: a recording of everything the server sent one
   person while a Last Light set piece went off, played back through the real
   client -- the survival view, the world's plugin, the place's own rigs --
   with pictures taken on the way.

     node tools/llpiece.js recording.json outdir */
'use strict';

var fs = require('fs');
var path = require('path');

function loadPlaywright() {
  var tries = ['playwright', '/opt/node22/lib/node_modules/playwright'];
  for (var i = 0; i < tries.length; i++) {
    try { return require(tries[i]); } catch (e) { /* next */ }
  }
  throw new Error('playwright is not installed');
}

var ROOT = path.resolve(__dirname, '..');
var ENGINE = ['engine/gl', 'engine/geometry', 'engine/shapes', 'engine/textures', 'engine/world_emblems',
              'engine/renderer', 'engine/avatar', 'engine/pet', 'engine/zombies', 'engine/particles',
              'engine/audio', 'ui/thumbs', 'game/settings', 'game/physics', 'game/hud', 'game/rigs',
              'game/fauna', 'game/mannequin', 'game/area_intro', 'game/survival', 'worlds/last_light_rigs',
              'worlds/last_light'];

(async function main() {
  var rec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), out = process.argv[3];
  var area = rec.map.markers.area;
  var browser = await loadPlaywright().chromium.launch({
    args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']
  });
  var page = await (await browser.newContext({ viewport: { width: 1280, height: 720 } })).newPage();
  var errors = [];
  page.on('pageerror', function (e) { errors.push(e.message); });
  page.on('console', function (m) { if (m.type() === 'error') errors.push(m.text()); });
  await page.setContent('<html data-ui="' + (rec.modern ? 'modern' : 'classic') + '"><body style="margin:0;' +
    'background:#000;color:#fff;font-family:Verdana,sans-serif"><canvas id="c" width="1280" height="720" ' +
    'style="width:1280px;height:720px;display:block"></canvas><div id="game-root"><div class="hud" ' +
    'style="position:fixed;inset:0"></div></div></body></html>');
  await page.addScriptTag({ content: 'window.BH = { user: { name: "Walker" }, world: { id: "last_light", mode: "survival" } };' });
  var sheets = ['static/css/game.css'].concat(rec.modern ? ['static/css/modern/core.css', 'static/css/modern/game.css'] : []);
  for (var s = 0; s < sheets.length; s++) await page.addStyleTag({ path: path.join(ROOT, sheets[s]) });
  var scripts = ENGINE.concat(['worlds/last_light/' + area]);
  for (var i = 0; i < scripts.length; i++) {
    await page.addScriptTag({ path: path.join(ROOT, 'static/js', scripts[i] + '.js') });
  }

  await page.evaluate(function (rec) {
    var r = new Renderer(document.getElementById('c'), { antialias: true });
    r.far = Math.max(1400, rec.map.fog || 0);
    r.setSky(rec.map.sky); r.setAmbient(rec.map.ambient); r.buildStatic(rec.map.parts);
    var noop = function () {};
    // as much of the Game View as the survival view and the plugin ask for
    var client = window.client = {
      map: rec.map, constants: rec.constants, physics: new Physics(rec.map, rec.constants), renderer: r,
      staticParts: rec.map.parts, rebuildStatic: noop, myId: rec.me, players: {}, state: {}, sounds: {}, prompts: [],
      local: { pos: rec.at.slice(), vel: [0, 0, 0], alive: true, health: 100, yaw: 0, pitch: 0, grounded: true },
      audio: { play: function (name) { client.sounds[name] = (client.sounds[name] || 0) + 1; } },
      hud: { toast: noop, hitmarker: noop, escape: function (text) { return String(text); },
             setPrompt: function (html) {
               if (html === client.prompt) return;
               client.prompt = html;
               if (html) client.prompts.push(client.t.toFixed(1) + ' s: ' + html.replace(/<[^>]*>/g, ''));
             } },
      particles: { burst: noop, spawn: noop }, volumeAt: function () { return 1; }, net: { send: noop }, drawShadow: noop
    };
    client.survival = new Survival(client);
    client.plugin = WorldPlugins.last_light(client);
    var handlers = {};
    var net = { on: function (kind, fn) { (handlers[kind] = handlers[kind] || []).push(fn); } };
    client.survival.bind(net); client.plugin.bind(net);
    net.on('snap', function (m) { client.survival.onSnapshot(m); });
    net.on('state', function (m) { client.state = m.s; client.survival.onState(m.s); });
    client.survival.onMap(rec.map); client.plugin.onMap(rec.map, true);
    client.t = rec.sent[0][0]; client.upTo = 0; client.most = 0;
    var tidy = Rigs.draw;
    Rigs.draw = function () {
      var n = tidy.apply(this, arguments);
      if (n > client.most) client.most = n;
      return n;
    };
    window.advance = function (to, eye, look) {
      client.cameraPosition = function () { return { eye: eye }; };
      var last = false;
      while (!last) {
        client.t += 1 / 30;
        last = client.t >= to;
        while (client.upTo < rec.sent.length && rec.sent[client.upTo][0] <= client.t) {
          var m = rec.sent[client.upTo++][1];
          (handlers[m.t] || []).forEach(function (fn) { fn(m); });
        }
        r.beginFrame(1 / 30);
        r.eye = eye;
        client.survival.draw(r, 1 / 30);
        client.plugin.draw(r, 1 / 30, client.t);
        if (last) { r.refreshAtlas(); r.setCameraMatrix(eye, look, 62); r.render(); }
      }
      return client.survival.pieceNow();
    };
  }, rec);

  var c = rec.map.markers.centre, cam = rec.cam, pictures = [];
  var eye = [cam[0] + c[0], cam[1], cam[2] + c[2]], look = [cam[3] + c[0], cam[4], cam[5] + c[2]];
  for (var k = 0; k < rec.times.length; k++) {
    var t = rec.times[k];
    var now = await page.evaluate(function (a) { return window.advance(a[0], a[1], a[2]); }, [t, eye, look]);
    var file = path.join(out, area + '_piece_' + t.toFixed(1) + (rec.modern ? '_modern' : '') + '.png');
    await page.screenshot({ path: file });
    pictures.push(file);
    console.log('  ' + t.toFixed(1) + ' s  ' + (now ? now.stage + ' ' + now.t.toFixed(1) + ' s in' : '-') + '  ' + file);
  }
  var seen = await page.evaluate(function () { return { prompts: client.prompts, sounds: client.sounds, most: client.most }; });
  console.log('the prompt read:\n    ' + (seen.prompts.join('\n    ') || '(nothing)'));
  console.log('heard: ' + Object.keys(seen.sounds).map(function (n) { return n + ' x' + seen.sounds[n]; }).join(', '));
  console.log('rig parts in a frame at most: ' + seen.most);
  if (errors.length) console.log('ERRORS\n    ' + errors.slice(0, 10).join('\n    '));
  await browser.close();
  process.exit(errors.length ? 1 : 0);
})().catch(function (e) { console.error(e); process.exit(1); });
